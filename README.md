# Week 4: Build It with Copilot, Then Critique It

A section attendance summary module built with GitHub Copilot, plus a written critique of the code it generated.

| File | What it is |
| --- | --- |
| `attendance.py` | Final module (Copilot v2 + my changes + the fixed inline suggestion) |
| `attendance_copilot_v1.py` | Copilot's first answer, unchanged |
| `attendance_copilot_v2.py` | Copilot's answer to the fix prompt, unchanged |
| `copilot_inline_suggestion.py` | Copilot's inline suggestion in VS Code, unchanged |
| `SPEC_AND_CRITIQUE.pdf` / `.md` | Specification and critique (one document) |
| `PROMPTS.md` | The prompts I used and what Copilot did |
| `SPEC.md` | The specification on its own |
| `tests/test_attendance.py` | 18 tests (14 written from the spec before any code, 4 added after review) |
| `test_results_v1.txt`, `test_results_v2.txt`, `test_results_final.txt` | Test runs for each version |
| `data/attendance_sample.csv` | Invented sample data (no real students) |

## Run

```bash
pip install pytest
python attendance.py data/attendance_sample.csv
python -m pytest -v
```
