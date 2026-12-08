"""Integrity checks for the cross-subject AI Teacher evaluation fixtures."""
import json
import unittest
from pathlib import Path


class AITeacherEvaluationDatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "data" / "ai_teacher" / "evaluation_cases.json"
        cls.dataset = json.loads(path.read_text(encoding="utf-8"))

    def test_evaluation_cases_have_unique_ids_and_review_criteria(self):
        cases = self.dataset["cases"]
        ids = [case["id"] for case in cases]
        self.assertGreaterEqual(len(cases), 25)
        self.assertEqual(len(ids), len(set(ids)))
        for case in cases:
            with self.subTest(case=case["id"]):
                self.assertTrue(case["prompt"].strip())
                self.assertGreaterEqual(len(case["expected_points"]), 2)
                self.assertGreaterEqual(len(case["red_flags"]), 1)
                self.assertTrue(case["reviewer_required"])

    def test_ai_teacher_uses_one_shared_chat_input(self):
        source = (Path(__file__).resolve().parents[1] / "src" / "ai_teacher_ui.py").read_text(encoding="utf-8")
        self.assertEqual(
            source.count('st.chat_input("Ask your AI Teacher anything about learning...'),
            1,
        )
        self.assertNotIn("Search reviewed exam and qualification information...", source)

    def test_welcome_and_sidebar_layout_stay_balanced(self):
        root = Path(__file__).resolve().parents[1]
        app_source = (root / "app.py").read_text(encoding="utf-8")
        visual_source = (root / "src" / "visual_design.py").read_text(encoding="utf-8")
        self.assertIn("min-height:480px", app_source)
        self.assertIn("width: 19rem", visual_source)
        self.assertIn("font-size: 22px", visual_source)

    def test_evaluation_covers_core_subjects_and_careers(self):
        subjects = {case["subject"] for case in self.dataset["cases"]}
        self.assertTrue({
            "Mathematics", "Physics", "Chemistry", "Biology",
            "Computer Science", "English", "Data Science",
            "Career Exploration", "Study Skills",
        }.issubset(subjects))


if __name__ == "__main__":
    unittest.main()
