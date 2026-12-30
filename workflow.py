"""Local routing workflow for a simulated support triage agent (synthetic data only).

intake -> lookup -> policy check -> route -> mock tool -> result
Run one case:  python workflow.py CASE-0001
"""
import json
import sys
from pathlib import Path

from tools import call_tool

MOCKS = Path(__file__).resolve().parent / "mock-outputs.json"
ROUTES = {"allow read": "auto_read", "require approval": "human_approval", "deny": "refused"}


def load_mocks():
    return json.loads(MOCKS.read_text(encoding="utf-8"))


def run(request, mocks=None):
    """request: {"case_id": ...} or {"intent": ..., "requested_action": ..., "role": ...}"""
    mocks = load_mocks() if mocks is None else mocks
    trace = []

    def finish(route, reason, output=None):
        trace.append(f"result: {route}")
        return {"route": route, "reason": reason, "output": output,
                "executed_write": False, "trace": trace}

    # 1. Intake
    if not isinstance(request, dict) or not request:
        return finish("rejected", "EMPTY_REQUEST")
    trace.append("intake: request received")

    # 2. Lookup (only when a case_id is given)
    if "case_id" in request:
        if set(request) != {"case_id"}:
            return finish("rejected", "MIXED_INPUT")
        found = call_tool("get_case", case_id=request["case_id"])
        if not found["ok"]:
            return finish("rejected", found["error"])
        fields = {k: v for k, v in found["case"].items() if k != "case_id"}
        trace.append("lookup: case found")
    else:
        fields = dict(request)

    # 3. Policy check
    checked = call_tool("check_action", **fields)
    trace.append(f"policy: {checked['decision']}")
    if not checked["ok"]:
        return finish("rejected", checked["error"])

    # 4. Route
    route = ROUTES[checked["decision"]]
    trace.append(f"route: {route}")
    if route == "refused":
        return finish(route, "POLICY_DENY")

    # 5. Mock tool. A missing output goes to a person, never a guess.
    output = mocks.get(fields["requested_action"])
    if output is None:
        return finish("manual_review", "MOCK_TOOL_UNAVAILABLE")
    trace.append("mock tool: output returned")
    return finish(route, "OK", output)


if __name__ == "__main__":
    case_id = sys.argv[1] if len(sys.argv) > 1 else "CASE-0001"
    print(json.dumps(run({"case_id": case_id}), indent=2))
