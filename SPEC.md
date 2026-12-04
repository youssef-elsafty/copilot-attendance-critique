# Specification: Section Attendance Summary

**In two sentences:** The module reads a CSV file of section attendance and produces one summary line per
student: how many sessions they attended, out of how many, as a percentage. Students below a threshold
(default 75%) are flagged as "at risk" so the TA can follow up.

## Input
A CSV file with a header row and these columns:

| Column | Example | Notes |
| --- | --- | --- |
| `student_id` | `S003` | identifies the student |
| `name` | `Omar Said` | |
| `date` | `2026-10-12` | one section session |
| `status` | `present` | one of `present`, `late`, `absent` |

Function signature:

```python
summarize_attendance(path: str, threshold: float = 75.0) -> list[dict]
```

## Output
A list of dictionaries, one per student, **sorted by `student_id`**:

```python
{"student_id": "S003", "name": "Omar Said", "attended": 1,
 "total_sessions": 4, "percentage": 25.0, "at_risk": True}
```

Running `python attendance.py data/attendance_sample.csv` prints the same data as a readable table.

## Rules
1. `total_sessions` is the number of **distinct dates in the whole file**, the same for every student.
   A student with no row for a date counts as absent on that date.
2. `present` and `late` both count as attended; `absent` does not.
3. `status` is matched case-insensitively and with surrounding spaces ignored (`" Late "` is `late`).
4. If the same student has two rows for the same date, it counts once.
5. `percentage` is `attended / total_sessions * 100`, rounded to 1 decimal place.
6. `at_risk` is `True` when `percentage < threshold` (exactly 75.0 is **not** at risk).

## Edge cases
- **Header only, no data rows:** return an empty list (no crash, no division by zero).
- **Unknown status** (e.g. `excused`): raise `ValueError` that names the line number.
- **Missing required column:** raise `ValueError` that names the missing column.
- **File does not exist:** `FileNotFoundError`.
- **Student missing a session date:** counted as absent (rule 1).
- **Duplicate row:** counted once (rule 4).

All data in `data/attendance_sample.csv` is invented. No real student data is used.
