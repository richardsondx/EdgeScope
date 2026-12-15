import unittest
import json
from html import unescape
from preview import page


class Preview(unittest.TestCase):
    def test_embedded_reports(self):
        for mode in ('moments','bins','band'):
            text=page(mode)
            report=json.loads(unescape(text.split('<pre>')[1].split('</pre>')[0]))
            self.assertEqual(report['mode'],mode)
            self.assertEqual(report['result']['kind'],'synthetic')
            self.assertIn(report['result']['verdict'],text.split('<pre>')[0])
