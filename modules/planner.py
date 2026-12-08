from datetime import date

def generate_study_plan(subjects, total_hours, exams=None):
    """
    Rule-based planner. Lower averages receive higher priority.
    Upcoming exams receive an additional priority boost.
    """
    if not subjects or total_hours <= 0:
        return []

    exams = exams or []
    today = date.today()
    weights = []
    for subject in subjects:
        average = float(subject["average"])
        priority = max(1, 100 - average)
        for exam in exams:
            if exam.get("status") != "Completed":
                try:
                    days_left = (date.fromisoformat(exam["due_date"]) - today).days
                    if 0 <= days_left <= 14 and subject["name"].lower() in exam["title"].lower():
                        priority += 20
                except (ValueError, KeyError):
                    pass
        weights.append(priority)

    total_weight = sum(weights)
    plan = []
    allocated = 0.0
    for index, (subject, weight) in enumerate(zip(subjects, weights)):
        if index == len(subjects) - 1:
            hours = round(total_hours - allocated, 2)
        else:
            hours = round(total_hours * weight / total_weight, 2)
            allocated += hours
        plan.append({"subject": subject["name"], "average": round(subject["average"], 1),
                     "priority": round(weight, 1), "hours": max(0, hours)})
    return plan
