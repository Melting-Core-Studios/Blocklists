import re
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
FIXTURES = [
  [
    "Tracking",
    "^(?:[a-z0-9-]+\\.)*(?:api|api-js|api-eu|api-js-eu)\\.mixpanel\\.com$",
    [
      "api.mixpanel.com",
      "api-js-eu.mixpanel.com"
    ],
    [
      "mixpanel.com",
      "docs.mixpanel.com",
      "api.mixpanel.com.example.org"
    ]
  ],
  [
    "Tracking",
    "^(?:[a-z0-9-]+\\.)*api[0-9]*\\.(?:eu\\.)?amplitude\\.com$",
    [
      "api3.amplitude.com",
      "api.eu.amplitude.com"
    ],
    [
      "amplitude.com",
      "help.amplitude.com",
      "api.amplitude.com.example.org"
    ]
  ],
  [
    "Tracking",
    "^browser-intake-[a-z0-9-]+\\.datadoghq\\.(?:com|eu)$",
    [
      "browser-intake-us3.datadoghq.com"
    ],
    [
      "api.datadoghq.com",
      "app.datadoghq.eu"
    ]
  ],
  [
    "Tracking",
    "^(?:bam|bam-cell)(?:-[a-z0-9-]+)?\\.nr-data\\.net$",
    [
      "bam-cell.nr-data.net",
      "bam-eu.nr-data.net"
    ],
    [
      "api.nr-data.net",
      "bam.nr-data.net.example.org"
    ]
  ],
  [
    "Advertising",
    "^adservice\\.google\\.(?:[a-z]{2}|(?:co|com)\\.[a-z]{2})$",
    [
      "adservice.google.de",
      "adservice.google.com.au"
    ],
    [
      "accounts.google.com.au",
      "adservice.google.com.au.example.org"
    ]
  ],
  [
    "Social",
    "^(?:pixel|analytics)(?:-[a-z0-9-]+)?\\.facebook\\.com$",
    [
      "pixel.facebook.com",
      "analytics-eu.facebook.com"
    ],
    [
      "graph.facebook.com",
      "www.facebook.com",
      "pixel.facebook.com.example.org"
    ]
  ],
  [
    "Social",
    "^analytics(?:-[a-z0-9-]+)?\\.tiktok\\.com$",
    [
      "analytics.tiktok.com",
      "analytics-us.tiktok.com"
    ],
    [
      "www.tiktok.com",
      "api.tiktok.com"
    ]
  ],
  [
    "Tracking",
    "^firebaselogging(?:-pa)?\\.googleapis\\.com$",
    [
      "firebaselogging-pa.googleapis.com"
    ],
    [
      "firebaseinstallations.googleapis.com",
      "maps.googleapis.com"
    ]
  ]
]
class CustomExpansion(unittest.TestCase):
    def test_patterns(self):
        for name, pattern, blocked, allowed in FIXTURES:
            self.assertIn('/' + pattern + '/', (ROOT / 'Custom/DNS' / (name + '.regex.txt')).read_text().splitlines())
            for host in blocked:
                self.assertIsNotNone(re.fullmatch(pattern, host), host)
            for host in allowed:
                self.assertIsNone(re.fullmatch(pattern, host), host)
    def test_plain_rules(self):
        for path in (ROOT / 'Custom/DNS').glob('*.txt'):
            if path.name.endswith('.regex.txt'):
                continue
            rules = [x for x in path.read_text().splitlines() if x and not x.startswith('!')]
            self.assertEqual(len(rules), len(set(rules)))
            for rule in rules:
                self.assertRegex(rule, r'^\|\|[a-z0-9.-]+\^$')
