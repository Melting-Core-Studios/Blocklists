import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = [
  [
    "Experimental/regex/tracking/antitrack.txt",
    [
      "eu.vortex-win.data.microsoft.com",
      "vortex-win-sandbox.data.microsoft.com",
      "mon-sg.byteoversea.com"
    ],
    [
      "login.microsoftonline.com",
      "graph.microsoft.com",
      "vortex-win.data.microsoft.com.example.org",
      "api.byteoversea.com"
    ]
  ],
  [
    "Experimental/regex/adblock/adblock_regex.txt",
    [
      "adservice.google.nl",
      "adservice.google.co.uk",
      "ads2.xiaomi.com"
    ],
    [
      "accounts.google.nl",
      "adservice.google.co.uk.example.org",
      "update.xiaomi.com",
      "ads2.example.com"
    ]
  ]
]

class CustomFilters(unittest.TestCase):
    def test_scoped_patterns(self):
        for path, blocked, allowed in FIXTURES:
            rules = [re.compile(line[1:-1]) for line in (ROOT / path).read_text().splitlines() if line.startswith('/')]
            for host in blocked:
                self.assertTrue(any(rule.fullmatch(host) for rule in rules), host)
            for host in allowed:
                self.assertFalse(any(rule.fullmatch(host) for rule in rules), host)

    def test_dns_provider_rules(self):
        for name in ["Google_blocker","Microsoft_blocker","Meta_blocker","Smartphone_tracking","AI_blocker"]:
            path = ROOT / 'Experimental/common_lists' / (name + '.txt')
            rules = [line for line in path.read_text().splitlines() if line and not line.startswith('!')]
            self.assertEqual(len(rules), len(set(rules)))
            for rule in rules:
                self.assertRegex(rule, r'^\|\|[a-z0-9.-]+\^$')

if __name__ == '__main__':
    unittest.main()
