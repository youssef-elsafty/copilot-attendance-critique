# function that returns only the students who are at risk
def get_at_risk_students(students):
    at_risk = []
    for student in students:
        if student['grade'] < 70 or student['attendance'] < 0.8:
            at_risk.append(student)
    return at_risk
