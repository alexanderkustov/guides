import tempfile
import unittest
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout
from scripts import security_review as s

class SecurityReviewTests(unittest.TestCase):
    def test_secret_values_never_printed(self):
        with redirect_stdout(StringIO()) as out:
            self.assertTrue(s.summarize_secrets([{"RuleID":"test","File":"demo.txt","StartLine":1,"Secret":"DO_NOT_PRINT","Match":"DO_NOT_PRINT","Line":"DO_NOT_PRINT"}],23))
        self.assertNotIn("DO_NOT_PRINT",out.getvalue())
    def test_secret_scan_inconclusive(self):
        for report, code in [([],23),([],2),([{}],0)]:
            with self.assertRaises(s.ScanUnavailable):
                s.summarize_secrets(report,code)
    def test_npm_result(self):
        with redirect_stdout(StringIO()):
            self.assertEqual(s.summarize_npm({"vulnerabilities":{"a":{"severity":"high","via":[]}},"metadata":{"vulnerabilities":{"info":0,"low":0,"moderate":0,"high":1,"critical":0}}},1),(True,True))
    def test_npm_unavailable(self):
        with self.assertRaises(s.ScanUnavailable):
            s.summarize_npm({"error":{"message":"endpoint failed"}},1)
    def test_python_no_vulnerabilities(self):
        with redirect_stdout(StringIO()):
            self.assertFalse(s.summarize_python({"dependencies":[{"name":"test","version":"1","vulns":[]}]},0))
    def test_python_skips_fail_closed(self):
        with self.assertRaises(s.ScanUnavailable):
            s.summarize_python({"dependencies":[{"name":"test","skip_reason":"missing"}]},0)
    def test_report_not_found(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(s.ScanUnavailable):
            s.load_report(Path(tmp)/"missing")
if __name__ == "__main__":
    unittest.main()

