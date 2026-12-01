"""Compile independent lists and keep the last published output on failure."""
import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

LISTS = (
    ("malvertising", "Malvertising_Blocklist/malvertising_blocklist.txt"),
    ("tracking", "Tracking_blocklist/full_anti_track.txt"),
    ("annoyances", "Annoyances_list/annoyances.txt"),
    ("adblocking", "AdBlocking/adblock.txt"),
    ("socials", "AntiSocials/asocial.txt"),
    ("nativetracking", "DeviceTracking/ostracking.txt"),
)
VOLATILE = ("! Last modified:", "! Version:")


def next_version(value):
    if value in (None, "", "auto"):
        value = "1.0"
    if not isinstance(value, str) or not re.fullmatch(r"\d+(?:\.\d+)+", value):
        raise ValueError(f"Unsupported list version: {value!r}")
    head, tail = value.rsplit(".", 1)
    return f"{head}.{int(tail) + 1}"


def comparable(text):
    return tuple(line for line in text.splitlines() if not line.startswith(VOLATILE))


def compile_one(output):
    config = output.parent / "compile-config.json"
    try:
        data = json.loads(config.read_text(encoding="utf-8"))
    except OSError as error:
        raise ValueError(f"Cannot read config: {error}") from error
    previous = data.get("version")
    version = next_version(previous)
    data["version"] = version
    with tempfile.TemporaryDirectory(prefix="blocklist-") as temp:
        candidate_config = Path(temp) / "compile-config.json"
        candidate_output = Path(temp) / "compiled.txt"
        candidate_config.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        for attempt in range(1, 3):
            candidate_output.unlink(missing_ok=True)
            try:
                subprocess.run(["hostlist-compiler", "-c", str(candidate_config), "-o", str(candidate_output)], check=True, timeout=240)
                candidate = candidate_output.read_text(encoding="utf-8-sig")
                lines = candidate.splitlines()
                if f"! Version: {version}" not in lines:
                    raise ValueError("Compiled list is missing its expected version header")
                if not any(line.strip() and not line.lstrip().startswith(("!", "#", "[")) for line in lines):
                    raise ValueError("Compiled list contains no filter rules")
                break
            except (subprocess.SubprocessError, OSError, ValueError) as error:
                print(f"Attempt {attempt}/2 failed: {error}", flush=True)
                if attempt == 2:
                    if isinstance(error, OSError):
                        raise ValueError(f"Compiler output unavailable: {error}") from error
                    raise
                time.sleep(5)
        existing = output.read_text(encoding="utf-8-sig") if output.exists() else ""
        if f"! Version: {previous}" in existing.splitlines() and comparable(candidate) == comparable(existing):
            return f"Unchanged ({previous})"
        # Write only after successful compilation and validation. CI publishes only
        # after this script finishes, so an unexpected write error cannot publish half a list.
        output.write_bytes(candidate_output.read_bytes())
        config.write_bytes(candidate_config.read_bytes())
        return f"Updated to {version}"


def main():
    failed = False
    results = []
    for key, path in LISTS:
        print(f"::group::{key}", flush=True)
        try:
            status = compile_one(Path(path))
        except (subprocess.SubprocessError, ValueError, UnicodeError) as error:
            failed = True
            status = "Failed; previous published list retained"
            print(f"::error::{key}: {error}", flush=True)
        # Filesystem errors outside a compiler subprocess are fatal to the run;
        # never publish a potentially half-written output/config pair.
        print(status, flush=True)
        print("::endgroup::", flush=True)
        results.append((key, status))
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as file:
            file.write("## Blocklist compilation\n\n| List | Result |\n| --- | --- |\n")
            for key, status in results:
                file.write(f"| {key} | {status} |\n")
    if output := os.environ.get("GITHUB_OUTPUT"):
        with open(output, "a", encoding="utf-8") as file:
            file.write(f"failed={str(failed).lower()}\n")
    elif failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
