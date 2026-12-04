import argparse
import csv


def summarize_attendance(path, threshold=75.0):
    """Summarize attendance using the distinct dates in the file as sessions."""
    import csv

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

    for student in students.values():
        attended = sum(
            status in {"present", "late"}
            for status in student["dates"].values()
        )
        raw_percentage = (
            attended / total_sessions * 100 if total_sessions else 0.0
        )

        summary.append({
            "student_id": student["student_id"],
            "name": student["name"],
            "attended": attended,
            "total_sessions": total_sessions,
            "percentage": round(raw_percentage, 1),
            "at_risk": raw_percentage < threshold,
        })

    return summary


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
