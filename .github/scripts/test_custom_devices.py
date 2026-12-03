import re
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
FIXTURES = [
  [
    "DeviceTelemetry",
    "^acr[0-9]+\\.samsungcloudsolution\\.com$",
    [
      "acr0.samsungcloudsolution.com",
      "acr12.samsungcloudsolution.com"
    ],
    [
      "update.samsungcloudsolution.com",
      "acr0.samsungcloudsolution.com.example.org"
    ]
  ],
  [
    "DeviceTelemetry",
    "^logservice[0-9]*\\.hicloud\\.com$",
    [
      "logservice.hicloud.com",
      "logservice12.hicloud.com"
    ],
    [
      "cloud.hicloud.com",
      "logservice.hicloud.com.example.org"
    ]
  ],
  [
    "SessionRecording",
    "^rs[0-9]*\\.fullstory\\.com$",
    [
      "rs.fullstory.com",
      "rs12.fullstory.com"
    ],
    [
      "app.fullstory.com",
      "rs12.fullstory.com.example.org"
    ]
  ],
  [
    "MobileAttribution",
    "^(?:launches|inapps|events|conversions)(?:-[a-z0-9-]+)?\\.appsflyer\\.com$",
    [
      "launches.appsflyer.com",
      "events-eu.appsflyer.com"
    ],
    [
      "www.appsflyer.com",
      "support.appsflyer.com",
      "events.appsflyer.com.example.org"
    ]
  ]
]
class DevicePatterns(unittest.TestCase):
    def test_patterns(self):
        for name, pattern, blocked, allowed in FIXTURES:
            self.assertIn('/' + pattern + '/', (ROOT / 'Custom/DNS' / (name + '.regex.txt')).read_text().splitlines())
            for host in blocked:
                self.assertIsNotNone(re.fullmatch(pattern, host), host)
            for host in allowed:
                self.assertIsNone(re.fullmatch(pattern, host), host)
