"""Offline, retrieval-based Student Navigator with a locally trained intent classifier.

This module does not call a hosted model or external API. It trains a small
scikit-learn intent classifier from the bundled phrase examples and retrieves
answers from the bundled knowledge cards. Unsupported questions receive an
honest fallback instead of a fabricated answer.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET = ROOT / "data" / "navigator" / "offline_knowledge.json"
EXAM_TERMS = {
    "syllabus", "specification", "exam board", "awarding body", "grade threshold",
    "paper 1", "paper 2", "paper 3", "paper 4", "examination session",
    "qualification code", "assessment objective", "exam year",
}


def _clean(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


class OfflineNavigator:
    """Train intent classification and TF-IDF retrieval from local JSON data."""

    def __init__(self, dataset_path: str | Path = DEFAULT_DATASET):
        with Path(dataset_path).open(encoding="utf-8") as handle:
            payload = json.load(handle)
        if payload.get("schema_version") != "1.0":
            raise ValueError("Unsupported offline Navigator dataset schema.")
        examples = payload.get("training_examples", [])
        self.cards = payload.get("knowledge_cards", [])
        if len(examples) < 12 or len(self.cards) < 5:
            raise ValueError("The offline Navigator dataset is too small to initialise.")
        if any(not isinstance(row, dict) or not row.get("id") or not row.get("answer") for row in self.cards):
            raise ValueError("Every offline knowledge card needs an ID and an answer.")
        self.dataset_name = str(payload.get("dataset_name", "EduBridge Offline Learning Library"))
        self.dataset_version = str(payload.get("dataset_version", "unknown"))
        self.training_examples = examples
        self.intent_model = Pipeline([
            ("tfidf", TfidfVectorizer(lowercase=True, strip_accents="unicode", ngram_range=(1, 2), sublinear_tf=True)),
            ("classifier", LogisticRegression(max_iter=600, class_weight="balanced", random_state=42)),
        ])
        training_text = [_clean(row[0]) for row in examples]
        training_labels = [str(row[1]) for row in examples]
        if any(not text for text in training_text):
            raise ValueError("Training examples cannot be empty.")
        self.intent_model.fit(training_text, training_labels)
        self.intent_labels = tuple(self.intent_model.classes_)

        self.retrieval_vectorizer = TfidfVectorizer(
            lowercase=True, strip_accents="unicode", ngram_range=(1, 2),
            sublinear_tf=True, token_pattern=r"(?u)\b\w+\b",
        )
        self.card_texts = [
            _clean(" ".join([
                str(card.get("title", "")),
                str(card.get("category", "")),
                " ".join(map(str, card.get("questions", []))),
                " ".join(map(str, card.get("keywords", []))),
                str(card.get("answer", "")),
            ]))
            for card in self.cards
        ]
        self.card_matrix = self.retrieval_vectorizer.fit_transform(self.card_texts)

    @property
    def metadata(self) -> dict[str, Any]:
        return {
            "dataset_name": self.dataset_name,
            "dataset_version": self.dataset_version,
            "knowledge_cards": len(self.cards),
            "training_examples": len(self.training_examples),
            "intent_categories": len(self.intent_labels),
            "intent_labels": list(self.intent_labels),
            "runtime": "local_only",
        }

    def answer(
        self,
        question: str,
        *,
        jurisdiction: str | None = None,
        qualification: str | None = None,
        subject: str | None = None,
    ) -> dict[str, Any]:
        query = _clean(question)
        if len(query) < 3:
            return {"status": "needs_question", "answer": "Please enter a little more detail so I can search the offline learning library."}
        if len(query) > 800:
            return {"status": "too_long", "answer": "Please keep the question under 800 characters and focus on one learning topic."}

        probabilities = self.intent_model.predict_proba([query])[0]
        best_intent_index = int(probabilities.argmax())
        predicted_intent = str(self.intent_model.classes_[best_intent_index])
        intent_confidence = float(probabilities[best_intent_index])
        query_vector = self.retrieval_vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self.card_matrix).ravel()
        ranked = []
        for index, similarity in enumerate(similarities):
            card = self.cards[index]
            intent_bonus = 0.10 * intent_confidence if card.get("category") == predicted_intent else 0.0
            score = (0.90 * float(similarity)) + intent_bonus
            ranked.append((score, float(similarity), card))
        ranked.sort(key=lambda row: row[0], reverse=True)
        best_score, raw_similarity, best_card = ranked[0]

        exam_specific = any(term in query.casefold() for term in EXAM_TERMS) or bool(
            re.search(r"\b(IGCSE|GCSE|A level|AS level|IBDP|9618|9702|9709|9701)\b", query, re.I)
        )
        if exam_specific:
            try:
                from src.knowledge_base import EducationalKnowledgeBase
                kb = EducationalKnowledgeBase()
                official = kb.search(
                    query,
                    jurisdiction=jurisdiction if jurisdiction and jurisdiction != "Not specified" else None,
                    qualification=qualification if qualification and qualification != "Not specified" else None,
                    top_k=3,
                )
                if official and float(official[0].get("relevance_score", 0)) >= 0.075:
                    return {
                        "status": "official_records",
                        "title": "Relevant records in the EduBridge source library",
                        "answer": "I found locally stored source notes that may match your exam-related question. These are evidence excerpts, not a generated lesson. Check that the qualification, subject, year and examination series match before relying on them.",
                        "intent": predicted_intent,
                        "intent_confidence": round(intent_confidence, 3),
                        "score": float(official[0].get("relevance_score", 0)),
                        "sources": official,
                        "runtime": "local_only",
                    }
            except (OSError, ValueError, KeyError, TypeError):
                pass

        if best_score >= 0.105 and raw_similarity >= 0.085:
            return {
                "status": "answered",
                "title": str(best_card.get("title", "Learning guidance")),
                "answer": str(best_card["answer"]),
                "intent": predicted_intent,
                "intent_confidence": round(intent_confidence, 3),
                "score": round(best_score, 3),
                "category": str(best_card.get("category", "general")),
                "card_id": str(best_card.get("id", "")),
                "sources": [],
                "runtime": "local_only",
            }

        return {
            "status": "no_match",
            "title": "I don't have a reliable match yet",
            "answer": "I couldn't find a close enough answer in the offline learning library. I won't guess. Try asking about a specific study skill, revision method, learning plan, computer-science foundation or career exploration topic. You can also suggest a topic for the next EduBridge knowledge update.",
            "intent": predicted_intent,
            "intent_confidence": round(intent_confidence, 3),
            "score": round(best_score, 3),
            "sources": [],
            "runtime": "local_only",
        }
