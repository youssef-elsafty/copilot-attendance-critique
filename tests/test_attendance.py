"""Tests written from SPEC.md BEFORE looking at Copilot's code.
Run with:  python -m pytest -v
Each test name says which rule or edge case it checks.
"""
import pytest

from attendance import get_at_risk_students, summarize_attendance

SAMPLE = "data/attendance_sample.csv"
HEADER = "student_id,name,date,status\n"


def by_id(rows):
    return {r["student_id"]: r for r in rows}


def write_csv(tmp_path, text):
    p = tmp_path / "a.csv"
    p.write_text(text, encoding="utf-8")
    return str(p)


# ---------- the sample file (all values worked out by hand) ----------

def test_sample_sorted_by_student_id():
    rows = summarize_attendance(SAMPLE)
    assert [r["student_id"] for r in rows] == ["S001", "S002", "S003", "S004", "S005"]


def test_full_attendance():
    r = by_id(summarize_attendance(SAMPLE))["S001"]
    assert (r["attended"], r["total_sessions"], r["percentage"], r["at_risk"]) == (4, 4, 100.0, False)


def test_late_counts_as_attended_and_spaces_ignored():
    # S002: present, absent, " Late ", present -> 3 of 4
    r = by_id(summarize_attendance(SAMPLE))["S002"]
    assert (r["attended"], r["total_sessions"], r["percentage"]) == (3, 4, 75.0)


def test_exactly_threshold_is_not_at_risk():
    r = by_id(summarize_attendance(SAMPLE))["S002"]
    assert r["at_risk"] is False


def test_missing_date_counts_as_absent():
    # S003 has no row for 2026-10-19 -> 1 of 4, not 1 of 3
    r = by_id(summarize_attendance(SAMPLE))["S003"]
    assert (r["attended"], r["total_sessions"], r["percentage"], r["at_risk"]) == (1, 4, 25.0, True)


def test_duplicate_row_counted_once():
    # S004 has 2026-10-05 twice -> 3 of 4, not 4 of 5
    r = by_id(summarize_attendance(SAMPLE))["S004"]
    assert (r["attended"], r["total_sessions"], r["percentage"]) == (3, 4, 75.0)


def test_status_case_insensitive():
    # S005: "PRESENT", absent, absent, "present " -> 2 of 4
    r = by_id(summarize_attendance(SAMPLE))["S005"]
    assert (r["attended"], r["percentage"], r["at_risk"]) == (2, 50.0, True)


def test_name_is_kept():
    assert by_id(summarize_attendance(SAMPLE))["S003"]["name"] == "Omar Said"


# ---------- edge cases from the spec ----------

def test_header_only_returns_empty_list(tmp_path):
    assert summarize_attendance(write_csv(tmp_path, HEADER)) == []


def test_unknown_status_raises_with_line_number(tmp_path):
    path = write_csv(tmp_path, HEADER + "S001,A,2026-10-05,present\nS001,A,2026-10-12,excused\n")
    with pytest.raises(ValueError) as e:
        summarize_attendance(path)
    assert "3" in str(e.value)  # header is line 1, so the bad row is line 3


def test_missing_column_raises(tmp_path):
    path = write_csv(tmp_path, "student_id,name,date\nS001,A,2026-10-05\n")
    with pytest.raises(ValueError) as e:
        summarize_attendance(path)
    assert "status" in str(e.value)


def test_missing_file():
    with pytest.raises(FileNotFoundError):
        summarize_attendance("no_such_file.csv")


def test_custom_threshold():
    r = by_id(summarize_attendance(SAMPLE, threshold=80))["S004"]
    assert r["at_risk"] is True


def test_rounding_to_one_decimal(tmp_path):
    # 2 of 3 = 66.666... -> 66.7
    text = HEADER + ("S001,A,2026-10-05,present\nS001,A,2026-10-12,present\n"
                     "S001,A,2026-10-19,absent\n")
    r = summarize_attendance(write_csv(tmp_path, text))[0]
    assert r["percentage"] == 66.7


# ---------- added after reviewing Copilot's code (found by reading + probing) ----------

def test_output_sorted_when_input_unsorted(tmp_path):
    # The sample file is already in ID order, so the first sort test could not catch this.
    path = write_csv(tmp_path, HEADER + "S002,B,2026-10-05,present\nS001,A,2026-10-05,present\n")
    assert [r["student_id"] for r in summarize_attendance(path)] == ["S001", "S002"]


def test_at_risk_uses_the_rounded_percentage(tmp_path):
    # 2999 of 4000 = 74.975% -> shown as 75.0, so by rule 6 it is NOT at risk.
    rows = [f"S001,A,d{i:04d},present" for i in range(2999)]
    rows += [f"S001,A,d{i:04d},absent" for i in range(2999, 4000)]
    r = summarize_attendance(write_csv(tmp_path, HEADER + "\n".join(rows) + "\n"))[0]
    assert r["percentage"] == 75.0
    assert r["at_risk"] is False


# ---------- Copilot inline suggestion (get_at_risk_students) ----------

def test_get_at_risk_students_uses_the_summary():
    # Copilot's suggestion raised KeyError: 'grade' on this exact input.
    at_risk = get_at_risk_students(summarize_attendance(SAMPLE))
    assert [r["student_id"] for r in at_risk] == ["S003", "S005"]


def test_get_at_risk_students_empty():
    assert get_at_risk_students([]) == []
