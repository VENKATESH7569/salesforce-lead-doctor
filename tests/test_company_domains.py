import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_salesforce_lead_doctor import make_row
import salesforce_lead_doctor as doctor


ROOT = Path(__file__).resolve().parents[1]
CODE = "company_email_domain_mismatch"


def fixture(count, outsider="work@other.example", **changes):
    common = [
        make_row(company="Sample Company", email=f"member{i}@company.example")
        for i in range(count)
    ]
    return common + [make_row(company="sample company", email=outsider, **changes)]


class CompanyDomainTests(unittest.TestCase):
    def test_opt_in_and_threshold(self):
        for count, enabled, expected in [(3, True, 1), (3, False, 0), (2, True, 0)]:
            with self.subTest(count=count, enabled=enabled):
                found = [
                    item for item in doctor.audit(fixture(count), {"domain_mismatch": enabled})
                    if item.code == CODE
                ]
                self.assertEqual(len(found), expected)
                if found:
                    self.assertEqual(found[0].lead, "work@other.example")

    def test_free_mail_and_converted_leads_are_excluded(self):
        for records in (fixture(3, "example@gmail.com"), fixture(3, is_converted="true")):
            self.assertNotIn(CODE, [f.code for f in doctor.audit(records, {"domain_mismatch": True})])

    def test_cli_json_includes_the_flagged_row(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "leads.csv"
            with source.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow(["Id", "Company", "Email", "Status"])
                for row in fixture(3):
                    writer.writerow([row["lead_id"], row["company"], row["email"], row["status"]])
            report = subprocess.run(
                [sys.executable, str(ROOT / "salesforce_lead_doctor.py"), str(source),
                 "--domain-mismatch", "--format", "json", "--fail-on", "never"],
                capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(report.returncode, 0, report.stderr)
            self.assertIn(CODE, [item["code"] for item in json.loads(report.stdout)["findings"]])
