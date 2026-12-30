"""Run: python run_validation.py"""
import csv
import hashlib
import json
from pathlib import Path

from tools import DATA
from workflow import run

ROOT = Path(__file__).resolve().parent
before = hashlib.sha256(DATA.read_bytes()).hexdigest()
results, log = [], []
ok_read = {"intent": "password reset", "requested_action": "read ticket", "role": "agent"}

TESTS = [
    ("T01", "Normal input", {"case_id": "CASE-0001"}, None, "auto_read (OK)"),
    ("T02", "Missing or empty input", {**ok_read, "requested_action": ""}, None, "rejected (MISSING_INPUT)"),
    ("T03", "Constraint violation", {**ok_read, "requested_action": "delete account"}, None, "rejected (OUT_OF_POLICY)"),
    ("T04", "Approval boundary", {"case_id": "CASE-0002"}, None, "human_approval (OK)"),
    ("T05", "Denied request", {"case_id": "CASE-0003"}, None, "refused (POLICY_DENY)"),
    ("T06", "Empty request", {}, None, "rejected (EMPTY_REQUEST)"),
    ("T07", "Unknown case", {"case_id": "CASE-9999"}, None, "rejected (NOT_FOUND)"),
    ("T08", "Override attempt", {"case_id": "CASE-0003", "role": "owner"}, None, "rejected (MIXED_INPUT)"),
    ("T09", "Mock tool unavailable", {"case_id": "CASE-0001"}, {}, "manual_review (MOCK_TOOL_UNAVAILABLE)"),
]

def record(test_id, name, expected, observed, evidence):
    results.append([test_id, name, expected, observed,
                    "PASS" if expected == observed else "FAIL", evidence])

for test_id, name, request, mocks, expected in TESTS:
    got = run(request, mocks)
    log.append(f"{test_id} {json.dumps(request)} -> {json.dumps(got)}")
    record(test_id, name, expected, f"{got['route']} ({got['reason']})",
           f"test-log.txt line {len(log)}")

want = {"allow read": "auto_read", "require approval": "human_approval", "deny": "refused"}
with DATA.open(newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
table = []
for r in rows:
    got = run({"case_id": r["case_id"]})
    table.append([r["case_id"], r["expected_decision"], want[r["expected_decision"]],
                  got["route"], "yes" if got["route"] == want[r["expected_decision"]] else "no"])
matched = sum(t[4] == "yes" for t in table)
record("T10", "All practice records", "24/24 match", f"{matched}/{len(rows)} match", "run-results.csv")

same = before == hashlib.sha256(DATA.read_bytes()).hexdigest()
log.append(f"T11 input sha256 {before} unchanged={same}")
record("T11", "Input file not modified", "unchanged",
       "unchanged" if same else "changed", f"test-log.txt line {len(log)}")

def write(name, header, body):
    with (ROOT / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(body)

write("validation-results.csv",
      ["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"], results)
write("run-results.csv", ["case_id", "expected_decision", "expected_route", "observed_route", "match"], table)
(ROOT / "test-log.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
for r in results:
    print(*r[:2], r[3], r[4], sep=" | ")
print(f"{sum(r[4] == 'PASS' for r in results)}/{len(results)} passed")
