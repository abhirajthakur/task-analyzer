from django.test import TestCase
from datetime import date, timedelta
from tasks.scoring import (
    detect_circular_dependencies,
    calculate_urgency_score,
    calculate_effort_score,
    calculate_dependency_score,
    calculate_task_score,
    calculate_priority,
)


class TestScoringAlgorithm(TestCase):
    """Essential tests for the scoring algorithm core functionality."""

    def setUp(self):
        self.today = date.today()

    def test_circular_dependency_detection(self):
        """Test cycle detection - no cycle, simple cycle, self-dependency."""
        # No cycle
        no_cycle = {"task1": {"dependencies": ["task2"]}, "task2": {"dependencies": []}}
        self.assertEqual(detect_circular_dependencies(no_cycle), set())

        # Simple cycle
        cycle = {
            "task1": {"dependencies": ["task2"]},
            "task2": {"dependencies": ["task1"]},
        }
        self.assertTrue(len(detect_circular_dependencies(cycle)) > 0)

        # Self dependency
        self_cycle = {"task1": {"dependencies": ["task1"]}}
        self.assertIn("task1", detect_circular_dependencies(self_cycle))

    def test_urgency_score_calculation(self):
        """Test urgency scoring for key scenarios."""
        self.assertEqual(calculate_urgency_score(None), 0)  # No date
        self.assertEqual(calculate_urgency_score(self.today), 10)  # Due today
        self.assertEqual(
            calculate_urgency_score(self.today - timedelta(days=1)), 10
        )  # Overdue
        self.assertEqual(
            calculate_urgency_score(self.today + timedelta(days=1)), 9
        )  # Due soon
        self.assertEqual(
            calculate_urgency_score(self.today + timedelta(days=5)), 7
        )  # Due this week

    def test_effort_and_dependency_scores(self):
        """Test effort scoring (inverse) and dependency counting."""
        # Effort: higher hours = lower score
        self.assertGreater(calculate_effort_score(1), calculate_effort_score(10))
        self.assertEqual(
            calculate_effort_score(0), 10 / (1 + 1 / 2)
        )  # Zero defaults to 1

        # Dependencies: count how many tasks depend on this one
        tasks = {
            "task1": {"dependencies": []},
            "task2": {"dependencies": ["task1"]},
            "task3": {"dependencies": ["task1"]},
        }
        self.assertEqual(
            calculate_dependency_score("task1", tasks), 4
        )  # 2 dependents * 2

    def test_task_score_calculation(self):
        """Test overall task scoring with weights and cycle penalty."""
        task = {
            "title": "test",
            "due_date": self.today,
            "estimated_hours": 2,
            "importance": 8,
        }
        tasks_dict = {"test": task}

        # Basic scoring
        score = calculate_task_score(task, tasks_dict)
        self.assertIsInstance(score, float)
        self.assertGreater(score, 0)

        # Cycle penalty reduces score by 30%
        score_no_cycle = calculate_task_score(task, tasks_dict, has_cycle=False)
        score_with_cycle = calculate_task_score(task, tasks_dict, has_cycle=True)
        self.assertAlmostEqual(score_with_cycle, score_no_cycle * 0.7, places=2)

    def test_priority_calculation_main_function(self):
        """Test main priority function with sorting and structure."""
        tasks = [
            {
                "title": "urgent",
                "due_date": self.today,
                "estimated_hours": 1,
                "importance": 9,
                "dependencies": [],
            },
            {
                "title": "normal",
                "due_date": self.today + timedelta(days=7),
                "estimated_hours": 4,
                "importance": 5,
                "dependencies": [],
            },
            {
                "title": "blocking",
                "due_date": self.today + timedelta(days=14),
                "estimated_hours": 2,
                "importance": 6,
                "dependencies": [],
            },
        ]

        # Empty list
        self.assertEqual(calculate_priority([]), [])

        # Multiple tasks - check sorting and structure
        result = calculate_priority(tasks)
        self.assertEqual(len(result), 3)

        # Scores should be in descending order
        scores = [task["score"] for task in result]
        self.assertEqual(scores, sorted(scores, reverse=True))

        # Check required fields exist
        required_fields = ["title", "score", "explanation", "cycle_penalty"]
        for field in required_fields:
            self.assertIn(field, result[0])

    def test_circular_dependency_integration(self):
        """Test cycle detection integrated with priority calculation."""
        circular_tasks = [
            {
                "title": "task_a",
                "due_date": self.today,
                "estimated_hours": 2,
                "importance": 5,
                "dependencies": ["task_b"],
            },
            {
                "title": "task_b",
                "due_date": self.today,
                "estimated_hours": 2,
                "importance": 5,
                "dependencies": ["task_a"],
            },
        ]

        result = calculate_priority(circular_tasks)

        # Both tasks should have cycle penalty and explanation
        for task in result:
            self.assertTrue(task["cycle_penalty"])
            self.assertIn("circular dependency", task["explanation"].lower())

    def test_edge_cases_and_defaults(self):
        """Test missing fields, extreme values, and default handling."""
        # Minimal task with missing fields
        minimal_task = {"title": "minimal"}
        result = calculate_priority([minimal_task])

        self.assertEqual(len(result), 1)
        task = result[0]
        self.assertEqual(task["importance"], 5)  # Default
        self.assertEqual(task["estimated_hours"], 1)  # Default
        self.assertGreater(task["score"], 0)

        # Large estimated hours shouldn't break anything
        large_task = {
            "title": "large",
            "estimated_hours": 1000000,
            "importance": 10,
            "dependencies": [],
        }
        score = calculate_task_score(large_task, {"large": large_task})
        self.assertIsInstance(score, float)
        self.assertGreater(score, 0)
