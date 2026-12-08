import unittest
from modules.analytics import calculate_average, get_weak_subjects
from modules.interpreter import evaluate_command
from modules.planner import generate_study_plan

class AnalyticsTests(unittest.TestCase):
    def test_average(self):
        self.assertEqual(calculate_average([80, 70, 90]), 80)

    def test_empty_average(self):
        self.assertEqual(calculate_average([]), 0)

    def test_weak_subjects(self):
        data = [{"name": "Math", "average": 55}, {"name": "English", "average": 90}]
        self.assertEqual([x["name"] for x in get_weak_subjects(data)], ["Math"])

class InterpreterTests(unittest.TestCase):
    def test_average_command(self):
        self.assertEqual(evaluate_command("AVERAGE(80,70,90)")["value"], 80)

    def test_pass_command(self):
        self.assertTrue(evaluate_command("PASS(65)")["value"])

    def test_eligible_command(self):
        self.assertTrue(evaluate_command("ELIGIBLE(45,TRUE)")["value"])

    def test_invalid_command(self):
        self.assertFalse(evaluate_command("UNKNOWN(10)")["ok"])

    def test_invalid_mark(self):
        self.assertFalse(evaluate_command("PASS(150)")["ok"])

class PlannerTests(unittest.TestCase):
    def test_plan_allocates_hours(self):
        subjects = [{"name": "Math", "average": 50}, {"name": "English", "average": 90}]
        plan = generate_study_plan(subjects, 10)
        self.assertAlmostEqual(sum(item["hours"] for item in plan), 10, places=2)
        self.assertGreater(plan[0]["hours"], plan[1]["hours"])

if __name__ == "__main__":
    unittest.main()
