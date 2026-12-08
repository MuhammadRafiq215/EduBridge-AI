import unittest

from src.offline_navigator import OfflineNavigator


class TestOfflineNavigator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = OfflineNavigator()

    def test_trains_a_broader_local_knowledge_library(self):
        metadata = self.engine.metadata
        self.assertEqual(metadata["runtime"], "local_only")
        self.assertGreaterEqual(metadata["knowledge_cards"], 95)
        self.assertGreaterEqual(metadata["training_examples"], 300)
        self.assertGreaterEqual(metadata["intent_categories"], 10)
        self.assertGreaterEqual(len(metadata["knowledge_categories"]), 12)

    def test_answers_supported_questions_across_subjects(self):
        cases = [
            ("Can you explain recursion in simple words?", "computer_science"),
            ("Explain Newton's laws of motion", "physics"),
            ("How does photosynthesis work in plants?", "biology"),
            ("How do I balance a chemical equation?", "chemistry"),
            ("What is a quadratic equation?", "mathematics"),
            ("What is overfitting in machine learning?", "data_science"),
            ("How can I evaluate a reliable source?", "research_skills"),
        ]
        for question, category in cases:
            with self.subTest(question=question):
                result = self.engine.answer(question)
                self.assertEqual(result["status"], "answered", result)
                self.assertEqual(result["category"], category, result)
                self.assertEqual(result["runtime"], "local_only")

    def test_recovers_common_spelling_mistakes_in_student_questions(self):
        result = self.engine.answer("Can you explain a qudratic function?")
        self.assertEqual(result["status"], "answered", result)
        self.assertEqual(result["category"], "mathematics", result)
        self.assertIn("parabola", result["answer"].lower())

    def test_does_not_invent_answers_for_unknown_questions(self):
        result = self.engine.answer("What is the capital of a fictional planet called Zorblax?")
        self.assertEqual(result["status"], "no_match")
        self.assertIn("won't guess", result["answer"].lower())

    def test_rejects_empty_and_oversized_questions(self):
        self.assertEqual(self.engine.answer("  ")["status"], "needs_question")
        self.assertEqual(self.engine.answer("x" * 801)["status"], "too_long")



    def test_quadratic_functions_have_a_dedicated_explanation(self):
        result = self.engine.answer("Explain quadratic functions in simple words")
        self.assertEqual(result["status"], "answered", result)
        self.assertEqual(result["category"], "mathematics")
        self.assertIn("parabola", result["answer"].lower())
        self.assertIn("vertex", result["answer"].lower())

if __name__ == "__main__":
    unittest.main()
