import argparse
import csv


def summarize_attendance(path, threshold=75.0):
    """Summarize attendance using the distinct dates in the file as sessions."""
    required = {"student_id", "name", "date", "status"}
    sessions = set()
    students = {}

    with open(path, newline="", encoding="utf-8-sig") as csvfile:
        reader = csv.DictReader(csvfile)
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(
                f"CSV is missing required columns: {', '.join(sorted(missing))}"
            )

        for line_number, row in enumerate(reader, start=2):
            student_id = row["student_id"].strip()
            name = row["name"].strip()
            date = row["date"].strip()
            status = row["status"].strip().lower()

            if status not in {"present", "late", "absent"}:
                raise ValueError(
                    f"Invalid status on CSV line {line_number}: {row['status']!r}"
                )

            sessions.add(date)

            if student_id not in students:
                students[student_id] = {
                    "student_id": student_id,
                    "name": name,
                    "dates": {},
                }

            # Keep only the first row for a student on a given date.
            students[student_id]["dates"].setdefault(date, status)

    total_sessions = len(sessions)
    summary = []

    for student in sorted(students.values(), key=lambda s: s["student_id"]):
        attended = sum(
            status in {"present", "late"}
            for status in student["dates"].values()
        )
        percentage = round(
            attended / total_sessions * 100 if total_sessions else 0.0, 1
        )

        summary.append({
            "student_id": student["student_id"],
            "name": student["name"],
            "attended": attended,
            "total_sessions": total_sessions,
            "percentage": percentage,
            "at_risk": percentage < threshold,  # same number the user sees
        })

    return summary


def get_at_risk_students(summary):
    """Return only the students flagged at_risk in a summarize_attendance() result.

    Started from Copilot's inline suggestion, which guessed 'grade' and
    'attendance' keys that do not exist here; rewritten to use 'at_risk'.
    """
    return [student for student in summary if student["at_risk"]]


def main():
    parser = argparse.ArgumentParser(description="Summarize student attendance from a CSV file.")
    parser.add_argument("path", help="Path to the attendance CSV file")
    args = parser.parse_args()

    summary = summarize_attendance(args.path)
    headers = ("Student ID", "Name", "Attended", "Total Sessions", "Percentage", "At Risk")
    rows = [
        (
            item["student_id"],
            item["name"],
            str(item["attended"]),
            str(item["total_sessions"]),
            f'{item["percentage"]:.1f}%',
            "Yes" if item["at_risk"] else "No",
        )
        for item in summary
    ]

    widths = [
        max(len(headers[i]), *(len(row[i]) for row in rows))
        if rows else len(headers[i])
        for i in range(len(headers))
    ]

    print(" | ".join(value.ljust(widths[i]) for i, value in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(value.ljust(widths[i]) for i, value in enumerate(row)))


if __name__ == "__main__":
    main()
