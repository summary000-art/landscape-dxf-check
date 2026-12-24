import unittest
from check import audit

def sample(body="", unit="4"):
    return (f"0\nSECTION\n2\nHEADER\n9\n$INSUNITS\n70\n{unit}\n0\nENDSEC\n"
            f"0\nSECTION\n2\nENTITIES\n{body}0\nENDSEC\n0\nEOF\n").encode()

class Tests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(audit(sample("0\nLINE\n10\n1\n11\n2\n")), [])

    def test_units(self):
        self.assertEqual(audit(sample(unit="6"))[0]["rule"], "CHECK_MM")

    def test_text_color(self):
        issues = audit(sample("0\nTEXT\n420\n255\n1\n??\n"))
        self.assertEqual([x["rule"] for x in issues], ["NON_ACI_COLOR", "REVIEW_TEXT"])

    def test_line(self):
        self.assertEqual(audit(sample("0\nLINE\n10\n1\n11\n1\n"))[0]["rule"], "ZERO_LENGTH")

    def test_broken(self):
        with self.assertRaises(ValueError):
            audit(sample()[:-5])
