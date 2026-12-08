from src.offline_navigator import OfflineNavigator


def test_offline_navigator_trains_its_local_intent_classifier():
    engine = OfflineNavigator()
    metadata = engine.metadata
    assert metadata["runtime"] == "local_only"
    assert metadata["knowledge_cards"] >= 20
    assert metadata["training_examples"] >= 25
    assert metadata["intent_categories"] >= 5


def test_offline_navigator_answers_a_supported_computer_science_question():
    result = OfflineNavigator().answer("Can you explain recursion in simple words?")
    assert result["status"] == "answered"
    assert "base case" in result["answer"].lower()
    assert result["runtime"] == "local_only"


def test_offline_navigator_does_not_invent_answers_for_unknown_questions():
    result = OfflineNavigator().answer("What is the capital of a fictional planet called Zorblax?")
    assert result["status"] == "no_match"
    assert "won't guess" in result["answer"].lower()


def test_offline_navigator_rejects_empty_and_oversized_questions():
    engine = OfflineNavigator()
    assert engine.answer("  ")["status"] == "needs_question"
    assert engine.answer("x" * 801)["status"] == "too_long"
