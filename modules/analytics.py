def calculate_average(values):
    """Return the arithmetic mean; return 0 for an empty collection."""
    numbers = list(values)
    return sum(numbers) / len(numbers) if numbers else 0

def get_performance_label(average):
    if average >= 85:
        return "Excellent"
    if average >= 70:
        return "Good"
    if average >= 60:
        return "Satisfactory"
    return "Needs support"

def get_weak_subjects(subjects, threshold=60):
    """Functional-style filtering: creates a new list without changing subjects."""
    return [subject for subject in subjects if subject["average"] < threshold]
