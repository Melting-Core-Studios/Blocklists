# MCS standalone custom filters

Independent of compiled GitHub Actions lists. Subscribe to DNS/Tracking.txt, DNS/Advertising.txt, DNS/Social.txt or DNS/Annoyances.txt individually. Optional .regex.txt companions target provider-scoped hostname families; do not assume all generated variants exist or are tracking. DNS engines differ in regex support. Browser/Privacy.txt is separate. These are candidate filters, not a verified production release. Blocking analytics and advertising SDK infrastructure may affect applications, embedded widgets and consent workflows. No global keyword regex, no blanket social network blocks. First-party CNAME detection requires resolver support or DNS observations; these static lists cannot guarantee it.

## Optional specialist subscriptions

- DNS/DeviceTelemetry.txt: operating systems and smart TVs; may disable diagnostics or TV recommendations.
- DNS/MobileAttribution.txt: attribution SDK collection; may affect referral rewards.
- DNS/SessionRecording.txt: replay and behavioral recording; may affect feedback widgets.
- DNS/Fingerprinting.txt: fingerprinting services; may affect fraud prevention and authentication. Opt in separately.

Corresponding regex companions are optional where present. Hostnames are candidate endpoints based on known naming and service roles, not independently verified current DNS observations. No claim of complete CNAME detection.
