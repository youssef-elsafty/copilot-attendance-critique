import argparse
import csv


def summarize_attendance(path, threshold=75.0):
    """Summarize attendance records, returning one result per student."""
    students = {}

    with open(path, newline="", encoding="utf-8-sig") as csvfile:
        reader = csv.DictReader(csvfile)
        required = {"student_id", "name", "date", "status"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")

        for line_number, row in enumerate(reader, start=2):
            student_id = row["student_id"].strip()
            name = row["name"].strip()
            status = row["status"].strip().lower()

            if status not in {"present", "late", "absent"}:
                raise ValueError(
                    f"Invalid status on CSV line {line_number}: {row['status']!r}"
                )

            if student_id not in students:
                students[student_id] = {
                    "student_id": student_id,
                    "name": name,
                    "attended": 0,
                    "total_sessions": 0,
                }

            student = students[student_id]
            student["total_sessions"] += 1
            if status in {"present", "late"}:
                student["attended"] += 1

    summary = []
    for student in students.values():
        total = student["total_sessions"]
        percentage = round(student["attended"] / total * 100, 1) if total else 0.0
        summary.append({
            **student,
            "percentage": percentage,
            "at_risk": percentage < threshold,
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
