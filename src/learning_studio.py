"""Grounded flashcard and self-check study sessions from EduBridge's local library.

Cards are transformed from existing knowledge records; this module does not
generate facts, invent answer keys, or claim subject-expert verification.
"""
from __future__ import annotations

from typing import Any

SUBJECT_FILTERS = {
    "All subjects": (),
    "Mathematics": ("math", "algebra", "calculus", "statistics"),
    "Physics": ("physics",),
    "Chemistry": ("chemistry",),
    "Biology": ("biology",),
    "Computer Science": ("computer_science", "computer science", "programming", "computing"),
    "English": ("english", "literature", "language"),
}


def _as_list(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value] if value.strip() else []
    if isinstance(value, (list, tuple)):
        return [str(item).strip() for item in value if str(item).strip()]
    return []


def build_study_deck(
    cards: list[dict[str, Any]],
    *,
    subject: str = "All subjects",
    query: str = "",
    limit: int = 80,
) -> list[dict[str, str]]:
    """Create a bounded deck using only text already present in knowledge cards."""
    if subject not in SUBJECT_FILTERS:
        raise ValueError("Choose a supported subject filter.")
    if isinstance(limit, bool) or not 1 <= int(limit) <= 200:
        raise ValueError("Deck size must be between 1 and 200.")
    terms = SUBJECT_FILTERS[subject]
    needle = str(query or "").strip().casefold()[:120]
    deck = []
    seen = set()
    for card in cards if isinstance(cards, list) else []:
        if not isinstance(card, dict):
            continue
        title = str(card.get("title", "")).strip()
        answer = str(card.get("answer", "")).strip()
        category = str(card.get("category", "general")).strip()
        card_id = str(card.get("id", "")).strip()
        if not title or not answer or not card_id or card_id in seen:
            continue
        category_key = category.casefold()
        if terms and not any(term in category_key for term in terms):
            continue
        questions = _as_list(card.get("questions"))
        prompt = questions[0] if questions else f"Explain {title} in your own words."
        searchable = " ".join([
            title, category, prompt, answer,
            " ".join(_as_list(card.get("keywords"))),
            " ".join(_as_list(card.get("concepts"))),
        ]).casefold()
        if needle and needle not in searchable:
            continue
        seen.add(card_id)
        deck.append({
            "id": card_id,
            "title": title,
            "category": category,
            "prompt": prompt,
            "answer": answer,
            "question_count": str(len(questions)),
        })
        if len(deck) >= int(limit):
            break
    return deck


def update_study_progress(
    progress: dict[str, str] | None, card_id: str, outcome: str
) -> dict[str, str]:
    """Return a validated copy of session progress for one reviewed card."""
    if not card_id or len(str(card_id)) > 160:
        raise ValueError("A valid learning-card ID is required.")
    if outcome not in {"remembered", "review"}:
        raise ValueError("Choose remembered or review.")
    updated = dict(progress or {})
    updated[str(card_id)] = outcome
    return updated


def summarise_study_progress(progress: dict[str, str] | None) -> dict[str, int]:
    values = list((progress or {}).values())
    remembered = sum(value == "remembered" for value in values)
    review = sum(value == "review" for value in values)
    return {"reviewed": remembered + review, "remembered": remembered, "review": review}
