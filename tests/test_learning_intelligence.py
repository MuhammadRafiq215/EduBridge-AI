import unittest

from src.learning_intelligence import LearningIntelligenceEngine


class LearningIntelligenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = LearningIntelligenceEngine()

    def test_expanded_library_has_unique_ids_and_subject_coverage(self):
        ids = [card.get("id") for card in self.engine.cards]
        self.assertGreaterEqual(len(ids), 210)
        self.assertEqual(len(ids), len(set(ids)))
        for query, subject in (
            ("Explain osmosis and water potential", "Biology"),
            ("How does Ohms law relate voltage and current", "Physics"),
            ("What is a primary key in SQL", "Computer Science"),
        ):
            result = self.engine.retrieve(query, subject=subject)
            self.assertEqual(result["status"], "grounded")
            self.assertTrue(result["lessons"])

    def test_retrieves_multiple_relevant_lessons_and_subject_context(self):
        result = self.engine.retrieve(
            "Explain quadratic equations and how factorising helps",
            subject="Mathematics",
            level="A Level",
        )
        self.assertEqual(result["status"], "grounded")
        self.assertGreaterEqual(len(result["lessons"]), 1)
        self.assertEqual(result["subject"], "Mathematics")
        self.assertIn("precise terminology", result["teaching_guidance"].lower())

    def test_only_explicit_prerequisites_are_labelled_as_prerequisites(self):
        result = self.engine.retrieve("Explain recursion", subject="Computer Science")
        self.assertEqual(result["status"], "grounded")
        self.assertIsInstance(result["explicit_prerequisites"], list)
        for link in result["concept_links"]:
            self.assertEqual(link["relationship"], "shared_library_concepts")

    def test_context_is_bounded_and_marks_general_learning_evidence(self):
        result = self.engine.retrieve("What is photosynthesis?", subject="Biology")
        context = self.engine.format_context(result, max_chars=1800)
        self.assertLessEqual(len(context), 1800)
        self.assertIn("NOT OFFICIAL EXAM RULES", context)

    def test_practice_prompt_uses_retrieved_learning_context(self):
        result = self.engine.retrieve("What is Ohm's law?", subject="Physics", level="Secondary")
        prompt = self.engine.build_practice_prompt(
            result, difficulty="Developing", practice_format="Apply a method"
        )
        self.assertIn("exactly three", prompt)
        self.assertIn("Ohm", prompt)
        self.assertIn("Apply a method", prompt)

    def test_self_reported_confidence_recommends_a_transparent_level(self):
        self.assertEqual(
            self.engine.retrieve("Explain recursion", subject="Computer Science", confidence=2)["recommended_difficulty"],
            "Foundations",
        )
        self.assertEqual(
            self.engine.retrieve("Explain recursion", subject="Computer Science", confidence=3)["recommended_difficulty"],
            "Developing",
        )
        self.assertEqual(
            self.engine.retrieve("Explain recursion", subject="Computer Science", confidence=5)["recommended_difficulty"],
            "Challenge",
        )

    def test_practice_prompt_supports_mcq_and_coding_formats(self):
        result = self.engine.retrieve("Explain recursion", subject="Computer Science")
        mcq = self.engine.build_practice_prompt(result, practice_format="Multiple choice")
        coding = self.engine.build_practice_prompt(result, practice_format="Coding exercise")
        self.assertIn("four plausible options", mcq)
        self.assertIn("input/output expectations", coding)

    def test_practice_prompt_requires_relevant_retrieval(self):
        empty = {"status": "no_match", "lessons": []}
        with self.assertRaises(ValueError):
            self.engine.build_practice_prompt(empty)




if __name__ == "__main__":
    unittest.main()
