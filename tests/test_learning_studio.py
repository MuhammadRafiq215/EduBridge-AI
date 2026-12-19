import unittest

from src.learning_studio import (
    build_study_deck,
    summarise_study_progress,
    update_study_progress,
)


class LearningStudioTests(unittest.TestCase):
    def setUp(self):
        self.cards = [
            {"id": "math-1", "title": "Linear equations", "category": "mathematics",
             "questions": ["What is a linear equation?"],
             "answer": "An equation whose variable has degree one.",
             "keywords": ["algebra"]},
            {"id": "physics-1", "title": "Newton's first law", "category": "physics",
             "questions": ["State Newton's first law."], "answer": "An object remains at rest or in uniform motion unless acted on by a resultant external force."},
            {"id": "empty", "title": "Missing answer", "category": "mathematics", "answer": ""},
        ]

    def test_deck_uses_existing_content_and_subject_filter(self):
        deck = build_study_deck(self.cards, subject="Mathematics")
        self.assertEqual(len(deck), 1)
        self.assertEqual(deck[0]["prompt"], "What is a linear equation?")
        self.assertEqual(deck[0]["answer"], self.cards[0]["answer"])

    def test_search_filters_existing_card_text(self):
        deck = build_study_deck(self.cards, query="resultant external force")
        self.assertEqual([row["id"] for row in deck], ["physics-1"])

    def test_missing_answers_and_duplicate_ids_are_skipped(self):
        deck = build_study_deck(self.cards + [self.cards[0]])
        self.assertEqual([row["id"] for row in deck], ["math-1", "physics-1"])

    def test_progress_is_validated_and_summarised(self):
        progress = update_study_progress({}, "math-1", "remembered")
        progress = update_study_progress(progress, "physics-1", "review")
        self.assertEqual(summarise_study_progress(progress),
                         {"reviewed": 2, "remembered": 1, "review": 1})
        with self.assertRaises(ValueError):
            update_study_progress(progress, "math-1", "guessed")

    def test_rejects_invalid_filters_and_limits(self):
        with self.assertRaises(ValueError):
            build_study_deck(self.cards, subject="Astronomy")
        with self.assertRaises(ValueError):
            build_study_deck(self.cards, limit=0)


if __name__ == "__main__":
    unittest.main()
