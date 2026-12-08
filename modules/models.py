class Subject:
    """Small OOP model representing one academic subject."""
    def __init__(self, name, marks):
        self.name = name
        self.marks = list(marks)

    def calculate_average(self):
        if not self.marks:
            return 0
        return sum(self.marks) / len(self.marks)
