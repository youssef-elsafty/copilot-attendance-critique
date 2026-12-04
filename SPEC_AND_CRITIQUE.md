# Build It with Copilot, Then Critique It

*Section Attendance Summary: specification and critique of the Copilot-generated code*

- **Name:** Youssef Elsafty
- **Role:** Teaching Assistant, Discrete Mathematics (BSC114), Faculty of Engineering, May University in Cairo
- **Tool:** GitHub Copilot Chat (github.com) and Copilot inline suggestions in VS Code, 4 to 5 December 2026

## Part 1: The Module

### What it does

Every week I record which students came to my Discrete Mathematics sections. This module reads that attendance as a CSV file and gives one line per student: sessions attended, out of how many, as a percentage. Students below a threshold (75% by default) are flagged as at risk so I can follow up with them.

### Specification (written before any code)

**Input:** a CSV file with the columns `student_id, name, date, status`, where status is `present`, `late` or `absent`. Function: `summarize_attendance(path, threshold=75.0)`.

**Output:** a list of dictionaries, one per student, sorted by student_id, with the keys `student_id, name, attended, total_sessions, percentage, at_risk`. Running `python attendance.py file.csv` prints the same data as a table.

**Rules:**

1. total_sessions is the number of distinct dates in the whole file, the same for every student. A student with no row for a date counts as absent on that date.
2. present and late count as attended; absent does not.
3. status is matched ignoring case and surrounding spaces (" Late " is late).
4. Two rows for the same student and date count once.
5. percentage = attended / total_sessions × 100, rounded to 1 decimal place.
6. at_risk is True when percentage is below the threshold; exactly 75.0 is not at risk.

**Edge cases:** a file with only the header returns an empty list; an unknown status (e.g. excused) raises ValueError with the line number; a missing column raises ValueError naming it; a missing file raises FileNotFoundError.

### How I built and checked it

Before asking Copilot anything, I wrote the specification, an invented sample file of 5 students (no real student data), and 14 pytest tests with expected values worked out by hand. I gave Copilot a first prompt in Copilot Chat, saved its answer unchanged, ran the tests, sent a second prompt with the failing tests, and ran the tests again. Then I used an inline suggestion in VS Code for one more function. The full prompts are in PROMPTS.md.

| Version | Who wrote it | Tests passed |
| --- | --- | --- |
| v1 | Copilot, prompt 1 | 11 of 14 |
| v2 | Copilot, prompt 2 | 14 of 14 (2 more problems found by review) |
| inline | Copilot in VS Code, prompt 3 | KeyError on the real data |
| final | v2 + my 5 changes | 18 of 18 (4 tests added after review) |

## Part 2: The Critique

### 3. What Copilot got right

- **Input checking.** It checks for missing columns and names them in the error (test_missing_column_raises passed).
- **Clean status values.** It uses .strip().lower(), so " Late " and "PRESENT" work (test_late_counts_as_attended_and_spaces_ignored and test_status_case_insensitive passed).
- **Useful error messages.** An unknown status raises ValueError with the correct CSV line number; it counts from 2 because line 1 is the header (test_unknown_status_raises_with_line_number passed).
- **No crash on an empty file.** A header-only file returns [] and the table prints only its header (test passed, and I ran the script on such a file).
- **A detail I did not ask for:** it opens the file with encoding="utf-8-sig", so a CSV saved from Excel with a hidden BOM character still works. I checked this with a BOM file.
- **Its second answer explained itself honestly,** including its own assumption that the first row wins when duplicate rows disagree.

### 4. What Copilot got wrong

**Problem 1: it counted rows, not sessions (v1, lines 35 to 37).**

```
student = students[student_id]
student["total_sessions"] += 1
if status in {"present", "late"}:
    student["attended"] += 1
```

*Input that showed it:* Omar (S003) has no row for 19 October. The code gave 1 of 3 (33.3%) instead of 1 of 4 (25.0%). *How I found it:* test_missing_date_counts_as_absent failed. *Why it matters:* this looks right but is dangerous. I tried a student with one present row in a file with three session dates: the code reported **100%, not at risk**, although he attended 1 of 3 sessions. The fewer rows a student has, the better he looks.

**Problem 2: duplicate rows counted twice (same lines).** *Input:* Sara (S004) has the 5 October row twice. The code gave 4 of 5 (80.0%) instead of 3 of 4 (75.0%). *How I found it:* test_duplicate_row_counted_once failed, and test_custom_threshold failed too: with a threshold of 80 she should be at risk but was not.

**Problem 3: an unstated assumption about order (v1 line 40, v2 line 47).**

```
for student in students.values():
```

The output follows the order students first appear in the file, not sorted by ID as the spec says. *How I found it:* my sorting test passed only because the sample file was already in order. Reading the loop, I saw there was no sort, then ran a 2-row file with S002 before S001: the output was ['S002', 'S001']. **Passing tests did not prove the code was correct.**

**Problem 4: the fix quietly changed another rule (v2, lines 52 to 62).**

```
raw_percentage = (
    attended / total_sessions * 100 if total_sessions else 0.0
)
...
"percentage": round(raw_percentage, 1),
"at_risk": raw_percentage < threshold,
```

In v1, at_risk used the rounded percentage. In v2, without mentioning it, Copilot switched to the unrounded value. *Input:* 2999 of 4000 sessions = 74.975%. The table shows **75.0%** but **At Risk: Yes**, which breaks rule 6 and would confuse anyone reading it. *How I found it:* by comparing v1 and v2 line by line, then testing that exact value.

**Problem 5: the inline suggestion invented its own data (prompt 3).**

```
def get_at_risk_students(students):
    at_risk = []
    for student in students:
        if student['grade'] < 70 or student['attendance'] < 0.8:
            at_risk.append(student)
    return at_risk
```

From one comment, Copilot assumed each student has a 'grade' and an 'attendance' fraction, and chose the limits 70 and 0.8 itself. None of this is in my data or my spec, and it did not say it was guessing. *Input:* the real output of summarize_attendance on the sample file. *Result:* KeyError: 'grade'. *How I found it:* I ran it on that output before keeping it. The code looks clean and reasonable, which is exactly why it is easy to accept with Tab without checking.

**Minor:** v2 adds `import csv` inside the function although it is already imported at the top of the file. It is harmless, but it shows the function was generated on its own, without looking at the rest of the file. **Outdated functions or libraries:** none found; csv and argparse are current standard-library modules.

### 5. What I had to change

| # | Change | How I checked it works |
| --- | --- | --- |
| 1 | Count distinct dates for total_sessions and keep one status per student per date (asked Copilot with prompt 2, accepted its v2). | The 3 failing tests passed; 14 of 14. |
| 2 | Sort the output: sorted(students.values(), key=lambda s: s["student_id"]). | New test_output_sorted_when_input_unsorted: failed on v2, passes now. |
| 3 | Round first, then compare: percentage = round(..., 1) and at_risk = percentage < threshold. | New test_at_risk_uses_the_rounded_percentage (74.975%): failed on v2, passes now. |
| 4 | Removed the duplicate import csv inside the function. | Full suite still passes. |
| 5 | Rewrote the inline suggestion as [s for s in summary if s["at_risk"]], using the flag summarize_attendance already computes, and added it to attendance.py. | New tests: it returns S003 and S005 for the sample, and [] for an empty list. 18 of 18 pass. |

Final result on the sample file:

```
Student ID | Name        | Attended | Total Sessions | Percentage | At Risk
-----------+-------------+----------+----------------+------------+--------
S001       | Ahmed Ali   | 4        | 4              | 100.0%     | No     
S002       | Mona Hassan | 3        | 4              | 75.0%      | No     
S003       | Omar Said   | 1        | 4              | 25.0%      | Yes    
S004       | Sara Nabil  | 3        | 4              | 75.0%      | No     
S005       | Karim Adel  | 2        | 4              | 50.0%      | Yes    
```

### What I learned

- Copilot was fast and good at the routine parts: reading the CSV, validation, error messages and printing a table.
- It was weak on rules I had not written down. It guessed (one row = one session) and the guess looked reasonable but was wrong.
- Writing the spec and tests before the code is what caught the problems. One problem passed the tests anyway, so I still had to read the code.
- A "fix" from Copilot needs the same checking as the first answer: v2 fixed two problems and introduced a new one without saying so.
- Inline suggestions are the easiest to trust and the easiest to get wrong: with only a comment for context, Copilot invented the data structure. Pressing Tab is not the same as checking.
