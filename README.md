# SWYNEX Task 02: Build agent workflow

Local routing workflow for a simulated support triage agent. All data and tool outputs are synthetic.

## Workflow (input to output)
    request -> intake -> case lookup -> policy check -> route -> mock tool -> result

| Route | When | Mock tool |
|---|---|---|
| auto_read | allow read | returns a mock ticket |
| human_approval | require approval | returns "pending human approval"; nothing changes |
| refused | deny | none |
| rejected | empty, missing, invalid or out-of-policy input | none |
| manual_review | mock tool output unavailable | none |

## Run
Python 3.8 or later, no extra packages:

    python workflow.py CASE-0002
    python run_validation.py

## Files
- `workflow.py`: the agent workflow
- `tools.py`: read-only tools from Task 01 (only the data path changed)
- `mock-outputs.json`: synthetic mock tool outputs
- `practice-data.csv`, `data-dictionary.csv`, `validation-template.csv`: supplied inputs, unchanged
- `validation-results.csv`, `run-results.csv`, `test-log.txt`: evidence
- `demo.png`: rendered image of the test output

## Decisions
- Rule-based routing, so every result is repeatable and explainable.
- `expected_decision` is used only to score results, never to route.
- A request with a case_id plus other fields is rejected, to stop overrides.
- If a mock tool has no output, a person reviews it.

## Assumptions
- The three intent/action pairs in the practice data are the whole policy.
- Role must be agent, owner or requester; it does not change the decision.

## Limitations
- The policy comes from the practice data, so 24/24 shows consistency, not accuracy on new cases.
- No language model, authentication or real ticket system is connected.
- The approval queue is a mock; approving is not implemented.
- The mock input file from the portal was not used; `mock-outputs.json` was created for this task.
