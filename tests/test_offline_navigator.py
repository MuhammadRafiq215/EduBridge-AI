import unittest

from src.offline_navigator import OfflineNavigator


class TestOfflineNavigator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = OfflineNavigator()

    def test_trains_a_broader_local_knowledge_library(self):
        metadata = self.engine.metadata
        self.assertEqual(metadata["runtime"], "local_only")
        self.assertEqual(metadata["retrieval_strategy"], "focused_plus_full_text_and_character_ngrams")
        self.assertGreaterEqual(metadata["knowledge_cards"], 930)
        self.assertGreaterEqual(metadata["training_examples"], 1600)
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

    def test_expanded_library_covers_additional_academic_foundations(self):
        cases = [
            ("How do I calculate probability for an even number on a die?", "mathematics", "favourable"),
            ("Explain differentiation as a gradient", "mathematics", "derivative"),
            ("How do I use Ohms law to find current?", "physics", "resistance"),
            ("What is the mole equation using mass and molar mass?", "chemistry", "molar mass"),
            ("Compare mitosis and meiosis", "biology", "chromosome"),
            ("What is a primary key in a relational database?", "computer_science", "primary key"),
            ("Why do we need a separate test set in machine learning?", "data_science", "test set"),
            ("Explain precision and recall from a confusion matrix", "data_science", "precision"),
            ("Does correlation prove causation?", "research_skills", "causal"),
            ("What is the difference between an independent and dependent clause?", "english_language", "clause"),
        ]
        for question, category, expected in cases:
            with self.subTest(question=question):
                result = self.engine.answer(question)
                self.assertEqual(result["status"], "answered", result)
                self.assertEqual(result["category"], category, result)
                self.assertIn(expected, result["answer"].lower())

    def test_version_2_4_library_retrieves_practical_and_university_foundations(self):
        cases = [
            ("What is SOH CAH TOA used for?", "mathematics", "hypotenuse"),
            ("What does a velocity time graph gradient show?", "physics", "acceleration"),
            ("Explain Le Chatelier principle", "chemistry", "equilibrium"),
            ("What is negative feedback in homeostasis?", "biology", "receptors"),
            ("How does a left join work in SQL?", "computer_science", "left join"),
            ("Why do I need cross validation?", "data_science", "cross-validation"),
            ("How do I reference sources and avoid plagiarism?", "research_skills", "acknowledging"),
            ("How do I make an argument with a thesis statement?", "english_language", "thesis"),
            ("How do I check if online information is true?", "digital_literacy", "source"),
            ("How do I build a good GitHub portfolio?", "career_exploration", "readme"),
            ("What is active recall?", "active_learning", "retriev"),
            ("What does evaluate mean in an exam question?", "exam_revision", "reasoned judgement"),
        ]
        for question, category, expected in cases:
            with self.subTest(question=question):
                result = self.engine.answer(question)
                self.assertEqual(result["status"], "answered", result)
                self.assertEqual(result["category"], category, result)
                self.assertIn(expected, result["answer"].lower())

    def test_answers_basic_chemistry_definition_without_subject_selection(self):
        result = self.engine.answer("What is chemistry?")
        self.assertEqual(result["status"], "answered", result)
        self.assertEqual(result["category"], "chemistry", result)
        self.assertIn("matter", result["answer"].lower())

    def test_recovers_common_spelling_mistakes_in_student_questions(self):
        result = self.engine.answer("Can you explain a qudratic function?")
        self.assertEqual(result["status"], "answered", result)
        self.assertEqual(result["category"], "mathematics", result)
        self.assertIn("parabola", result["answer"].lower())


    def test_core_subject_library_is_balanced_and_doubled(self):
        counts = {}
        for card in self.engine.cards:
            counts[card["category"]] = counts.get(card["category"], 0) + 1
        for category in ("mathematics", "physics", "chemistry", "biology", "computer_science"):
            with self.subTest(category=category):
                self.assertGreaterEqual(counts.get(category, 0), 100)

    def test_new_core_subject_foundations_are_retrievable(self):
        cases = [
            ("Explain logarithms in simple words", "mathematics"),
            ("What is Newton's third law?", "physics"),
            ("What are isotopes?", "chemistry"),
            ("Explain osmosis", "biology"),
            ("What is binary representation?", "computer_science"),
        ]
        for question, category in cases:
            with self.subTest(question=question):
                result = self.engine.answer(question)
                self.assertEqual(result["status"], "answered", result)
                self.assertEqual(result["category"], category, result)


    def test_second_subject_expansion_retrieves_new_topics(self):
        cases = [
            ("Explain complex numbers in simple words", "mathematics"),
            ("How do I calculate density?", "physics"),
            ("Explain stoichiometry", "chemistry"),
            ("What is protein synthesis?", "biology"),
            ("What are conditional statements in programming?", "computer_science"),
        ]
        for question, category in cases:
            with self.subTest(question=question):
                result = self.engine.answer(question)
                self.assertEqual(result["status"], "answered", result)
                self.assertEqual(result["category"], category, result)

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



    def test_third_subject_expansion_retrieves_new_foundation_topics(self):
        cases = [
            ("What does log base 2 of 8 mean?", "mathematics", "exponent"),
            ("A wave has frequency and wavelength; how do I find its speed?", "physics", "frequency"),
            ("What happens when magnesium reacts with copper ions in a redox reaction?", "chemistry", "electrons"),
            ("Why do enzymes stop working properly at high temperatures?", "biology", "active site"),
            ("What is the difference between an inner join and a left join?", "computer_science", "left join"),
        ]
        for question, category, expected in cases:
            with self.subTest(question=question):
                result = self.engine.answer(question)
                self.assertEqual(result["status"], "answered", result)
                self.assertEqual(result["category"], category, result)
                self.assertIn(expected, result["answer"].lower())




    def test_version_4_unseen_wording_retrieves_across_all_core_subjects(self):
        # Questions deliberately use phrasing different from the card titles.
        cases = [
            ("How do I find values that satisfy two linear equations at the same time?", "mathematics", "intersection"),
            ("An object is projected horizontally from a ledge; what happens to its horizontal velocity?", "physics", "horizontal"),
            ("Why does a catalyst not change the final equilibrium mixture?", "chemistry", "equilibrium"),
            ("How do plants get the carbon atoms needed to make sugar?", "biology", "carbon dioxide"),
            ("How does the LIFO rule determine which item is removed next?", "computer_science", "lifo"),
            ("How much heat is needed to warm a mass when its heat capacity is known?", "physics", "specific heat"),
            ("What is the role of the base case when a function calls itself?", "computer_science", "base case"),
            ("Why can structural isomers have different properties despite having the same molecular formula?", "chemistry", "isomers"),
            ("How do memory cells help the body respond on a second exposure?", "biology", "memory"),
            ("Which statistic measures dispersion of values around the mean?", "mathematics", "standard deviation"),
        ]
        for question, category, expected in cases:
            with self.subTest(question=question):
                result = self.engine.answer(question)
                self.assertEqual(result["status"], "answered", result)
                self.assertEqual(result["category"], category, result)
                self.assertIn(expected, result["answer"].lower())

    def test_simultaneous_equations_worked_example_is_retrievable(self):
        result = self.engine.answer("Show an example of solving simultaneous equations by elimination")
        self.assertEqual(result["status"], "answered", result)
        self.assertEqual(result["category"], "mathematics", result)
        self.assertIn("x=4", result["answer"].lower())
        self.assertIn("y=3", result["answer"].lower())

    def test_unknown_named_entity_question_still_returns_no_match(self):
        result = self.engine.answer("Explain the imaginary Zorblaxian quantum flower engine.")
        self.assertEqual(result["status"], "no_match")


if __name__ == "__main__":
    unittest.main()
