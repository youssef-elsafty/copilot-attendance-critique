# Copilot Prompt Log

- **Tools:** GitHub Copilot Chat on github.com (model setting: Auto) for prompts 1 and 2;
  GitHub Copilot inline suggestions in VS Code (Copilot Free) for prompt 3
- **Date:** 4 December 2026
- Copilot's raw answers are saved unchanged as `attendance_copilot_v1.py`, `attendance_copilot_v2.py`
  and `copilot_inline_suggestion.py`.

---

## Prompt 1: first version

```
Write a Python module attendance.py with a function summarize_attendance(path, threshold=75.0)
that reads a CSV file with columns student_id, name, date, status (present / late / absent) and
returns a list of dicts, one per student, with keys: student_id, name, attended, total_sessions,
percentage (rounded to 1 decimal) and at_risk (True if percentage is below the threshold). Late
counts as attended. Also add a main block that prints the summary as a table when run as:
python attendance.py file.csv
```

**What Copilot did:** wrote a complete 84-line module (`attendance_copilot_v1.py`) with column
checking, status validation with line numbers, and an aligned table printer using `argparse`.
**Result:** 11 of 14 tests passed (see `test_results_v1.txt`).

Note: the prompt did not mention the "distinct dates" or "duplicate rows" rules. That was deliberate:
it shows what Copilot assumes when a rule is not stated.

---

## Prompt 2: fix request after the tests failed

```
Two tests fail. test_missing_date_counts_as_absent: student S003 has rows for 2026-10-05,
2026-10-12 and 2026-10-26 but no row for 2026-10-19, and your code returns (1, 3, 33.3) instead
of (1, 4, 25.0). test_duplicate_row_counted_once: student S004 has the row for 2026-10-05 twice,
and your code returns (4, 5, 80.0) instead of (3, 4, 75.0). The rules from my spec are:
total_sessions is the number of distinct dates in the whole file and is the same for every
student, a student with no row for a date counts as absent on that date, and if the same student
has two rows for the same date it counts once. Fix summarize_attendance so it follows these rules.
Explain the change.
```

**What Copilot did:** rewrote `summarize_attendance` (`attendance_copilot_v2.py`). It now collects
all distinct dates, keeps one status per student per date ("the first row is used" when duplicates
conflict), and explained the change correctly.
**Result:** 14 of 14 original tests passed. Two further problems were then found by reading and
probing the code (see the critique); I fixed those by hand, without another prompt.

---

## Prompt 3: inline suggestion in VS Code

In a new file `test.py`, I typed only this comment, pressed Enter, typed `def ` and accepted the grey
suggestion with Tab:

```python
# function that returns only the students who are at risk
```

**What Copilot did:** suggested `get_at_risk_students(students)` (saved as `copilot_inline_suggestion.py`).
It checks `student['grade'] < 70 or student['attendance'] < 0.8`, keys and thresholds it invented.
**Result:** on the real output of `summarize_attendance` it raised `KeyError: 'grade'`.
I rewrote it to use the existing `at_risk` key and added it to `attendance.py` with 2 tests.

Setup note: inline suggestions first showed nothing because the folder was in Restricted Mode and
"Ghost text suggestions for Python" was switched off in the Copilot menu. Both had to be enabled.
