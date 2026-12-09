import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


REPORT = Path(__file__).resolve().parents[1] / "report.py"


class ReportStatusTests(unittest.TestCase):
    def test_html_counts_and_optional_exit_status(self):
        allowed = {"phase": "before-revoke", "status": 200, "passed": True}
        denied = {"phase": "after-revoke", "status": 403, "passed": True}
        unexpected = {"phase": "after-revoke", "status": 200, "passed": False}
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / "samples.json"
            output = Path(work) / "report.html"
            for rows, status, fraction, strict_exit in [
                ([], "NO DATA", "0 / 0", 1),
                ([allowed, denied], "PASS", "1 / 1", 0),
                ([allowed, denied, unexpected], "FAIL", "1 / 2", 1),
            ]:
                source.write_text(json.dumps({"recorded_at": "synthetic", "observations": rows}), encoding="utf-8")
                for options, expected in [([], 0), (["--fail-on-assertion"], strict_exit)]:
                    with self.subTest(status=status, options=options):
                        run = subprocess.run([sys.executable, str(REPORT), str(source), "--output", str(output), *options],
                                             capture_output=True)
                        self.assertEqual(run.returncode, expected, run.stderr)
                        page = output.read_text(encoding="utf-8")
                        self.assertIn(f">{status}<", page)
                        self.assertIn(f">{fraction}<", page)
