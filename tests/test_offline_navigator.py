from src.offline_navigator import OfflineNavigator


def test_offline_navigator_trains_a_broader_local_knowledge_library():
    metadata = OfflineNavigator().metadata
    assert metadata["runtime"] == "local_only"
    assert metadata["knowledge_cards"] >= 75
    assert metadata["training_examples"] >= 250
    assert metadata["intent_categories"] >= 10
    assert len(metadata["knowledge_categories"]) >= 12


def test_offline_navigator_answers_supported_questions_across_subjects():
    engine = OfflineNavigator()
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
        result = engine.answer(question)
        assert result["status"] == "answered", (question, result)
        assert result["category"] == category, (question, result)
        assert result["runtime"] == "local_only"


def test_offline_navigator_does_not_invent_answers_for_unknown_questions():
    result = OfflineNavigator().answer("What is the capital of a fictional planet called Zorblax?")
    assert result["status"] == "no_match"
    assert "won't guess" in result["answer"].lower()


def test_offline_navigator_rejects_empty_and_oversized_questions():
    engine = OfflineNavigator()
    assert engine.answer("  ")["status"] == "needs_question"
    assert engine.answer("x" * 801)["status"] == "too_long"
