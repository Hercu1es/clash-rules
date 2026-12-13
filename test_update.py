import json
import unittest
from update import parse, render


class TestRules(unittest.TestCase):
    rows = [{"ipv4Prefix": f"20.1.{i // 256}.{i % 256}/32"} for i in range(800)]
    sip = "SRTP traffic over UDP to and from the following CIDRs:<ul>" + "".join(
        f"<li><code>20.2.{i}.0/28</code></li>" for i in range(5)) + "</ul>"

    def build(self, rows, sip):
        return parse(json.dumps({"prefixes": rows}), sip)

    def test_dedup_and_order(self):
        rules = self.build(self.rows * 2, self.sip * 2)
        self.assertEqual(len(rules), 805)
        self.assertEqual(render(rules, ""), render(self.build(self.rows[::-1], self.sip), ""))

    def test_bad_sources(self):
        for rows, sip in [(self.rows, ""), ([], self.sip), (self.rows + [{"ipv4Prefix": "0.0.0.0/0"}], self.sip),
                          (self.rows, self.sip.replace("/28", "/8"))]:
            with self.assertRaises(ValueError):
                self.build(rows, sip)

    def test_loss(self):
        old = render(self.build(self.rows, self.sip), "")
        with self.assertRaises(ValueError):
            render(self.build(self.rows[:550], self.sip), old)
