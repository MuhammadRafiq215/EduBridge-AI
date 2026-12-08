"""Offline, retrieval-based Student Navigator with a locally trained intent classifier.

This module does not call a hosted model or external API. It trains a small
scikit-learn intent classifier from the bundled phrase examples and retrieves
answers from the bundled knowledge cards. Unsupported questions receive an
honest fallback instead of a fabricated answer.
"""
from __future__ import annotations

import difflib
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
        if any(not isinstance(row, dict) or not row.get("id") or not row.get("answer") or not row.get("category") for row in self.cards):
            raise ValueError("Every offline knowledge card needs an ID, category and answer.")
        card_ids = [str(card["id"]) for card in self.cards]
        if len(card_ids) != len(set(card_ids)):
            raise ValueError("Offline knowledge card IDs must be unique.")
        self.dataset_name = str(payload.get("dataset_name", "EduBridge Offline Learning Library"))
        self.dataset_version = str(payload.get("dataset_version", "unknown"))
        self.training_examples = examples
        self.intent_model = Pipeline([
            ("tfidf", TfidfVectorizer(lowercase=True, strip_accents="unicode", ngram_range=(1, 2), sublinear_tf=True, stop_words="english")),
            ("classifier", LogisticRegression(max_iter=600, class_weight="balanced", random_state=42)),
        ])
        training_text = [_clean(row[0]) for row in examples]
        training_labels = [str(row[1]) for row in examples]
        if any(not text for text in training_text):
            raise ValueError("Training examples cannot be empty.")
        self.intent_model.fit(training_text, training_labels)
        self.intent_labels = tuple(self.intent_model.classes_)

        self.retrieval_vectorizer = TfidfVectorizer(
            lowercase=True, strip_accents="unicode", ngram_range=(1, 3),
            sublinear_tf=True, token_pattern=r"(?u)\b\w+\b",
        )
        self.card_texts = [
            _clean(" ".join([
                str(card.get("title", "")),
                str(card.get("category", "")),
                " ".join(map(str, card.get("questions", []))),
                " ".join(map(str, card.get("keywords", []))),
                " ".join(map(str, card.get("examples", []))),
                " ".join(map(str, card.get("concepts", []))),
                str(card.get("answer", "")),
            ]))
            for card in self.cards
        ]
        self.card_matrix = self.retrieval_vectorizer.fit_transform(self.card_texts)
        # A focused index gives titles, learner-style questions and keywords more
        # influence than long explanatory answers. This reduces dilution when a
        # card has a detailed answer but the student's wording is short.
        self.focused_texts = [
            _clean(" ".join([
                str(card.get("title", "")),
                str(card.get("category", "")),
                " ".join(map(str, card.get("questions", []))),
                " ".join(map(str, card.get("keywords", []))),
                " ".join(map(str, card.get("examples", []))),
                " ".join(map(str, card.get("concepts", []))),
            ]))
            for card in self.cards
        ]
        self.focused_vectorizer = TfidfVectorizer(
            lowercase=True, strip_accents="unicode", ngram_range=(1, 3),
            sublinear_tf=True, token_pattern=r"(?u)\b\w+\b",
        )
        self.focused_matrix = self.focused_vectorizer.fit_transform(self.focused_texts)
        self.vocabulary = {
            token.casefold()
            for text in self.card_texts
            for token in re.findall(r"[a-zA-Z]{4,}", text)
        }
        # Character n-grams make retrieval more forgiving of everyday spelling mistakes
        # without silently rewriting the learner's question or requiring an external API.
        self.spelling_vectorizer = TfidfVectorizer(
            analyzer="char_wb", ngram_range=(3, 5), min_df=1,
            max_features=120000, sublinear_tf=True,
        )
        self.spelling_matrix = self.spelling_vectorizer.fit_transform(self.card_texts)

    @property
    def metadata(self) -> dict[str, Any]:
        return {
            "dataset_name": self.dataset_name,
            "dataset_version": self.dataset_version,
            "knowledge_cards": len(self.cards),
            "training_examples": len(self.training_examples),
            "intent_categories": len(self.intent_labels),
            "knowledge_categories": sorted({str(card.get("category", "general")) for card in self.cards}),
            "intent_labels": list(self.intent_labels),
            "runtime": "local_only",
            "spelling_tolerant_retrieval": True,
            "retrieval_strategy": "focused_plus_full_text_and_character_ngrams",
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
        # Correct only high-confidence, single-word spelling variants against the
        # curated lesson vocabulary; keep the original question in the conversation.
        corrected_tokens = []
        query_tokens = query.split()
        # If a question contains a capitalised name after its first word, avoid
        # fuzzy rewriting the rest of the question as well. Unknown named entities
        # should not be transformed into nearby lesson vocabulary.
        contains_proper_noun = any(index > 0 and token[:1].isupper() for index, token in enumerate(query_tokens))
        for token in query_tokens:
            clean_token = re.sub(r"[^a-zA-Z]", "", token).casefold()
            if len(clean_token) >= 5 and clean_token not in self.vocabulary and not contains_proper_noun:
                match = difflib.get_close_matches(clean_token, self.vocabulary, n=1, cutoff=0.84)
                if match:
                    token = re.sub(re.escape(clean_token), match[0], token, flags=re.IGNORECASE)
            corrected_tokens.append(token)
        retrieval_query = " ".join(corrected_tokens)
        query_vector = self.retrieval_vectorizer.transform([retrieval_query])
        full_text_similarities = cosine_similarity(query_vector, self.card_matrix).ravel()
        focused_query_vector = self.focused_vectorizer.transform([retrieval_query])
        focused_similarities = cosine_similarity(focused_query_vector, self.focused_matrix).ravel()
        character_vector = self.spelling_vectorizer.transform([retrieval_query])
        character_similarities = cosine_similarity(character_vector, self.spelling_matrix).ravel()
        # Prioritise the card's title, example questions and keywords while retaining
        # answer-text context and a smaller character n-gram signal for spelling variation.
        similarities = (
            0.58 * focused_similarities
            + 0.30 * full_text_similarities
            + 0.12 * character_similarities
        )
        ranked = []
        for index, similarity in enumerate(similarities):
            card = self.cards[index]
            intent_bonus = 0.10 * intent_confidence if card.get("category") == predicted_intent else 0.0
            card_id = str(card.get("id", "")).casefold()
            # When a query asks for an explanation, prefer explanatory records over
            # practice prompts. Practice cards remain indexed, but should not displace
            # the core concept or worked explanation for a direct teaching question.
            content_role_bonus = 0.025 if card_id.endswith("-concept") else (0.012 if card_id.endswith("-worked") else 0.0)
            practice_prompt_penalty = 0.055 if card_id.endswith("-practice") else 0.0
            score = (0.90 * float(similarity)) + intent_bonus + content_role_bonus - practice_prompt_penalty
            ranked.append((score, float(similarity), card))
        ranked.sort(key=lambda row: row[0], reverse=True)
        best_score, raw_similarity, best_card = ranked[0]

        # Character n-grams can make an unrelated named entity look similar to a
        # lesson title. Require at least one meaningful exact lexical anchor before
        # returning a curated answer; otherwise prefer the honest no-match response.
        stop_words = {
            "what", "when", "where", "which", "who", "whom", "whose", "why", "how",
            "does", "doing", "done", "have", "has", "had", "will", "would", "could",
            "should", "can", "may", "might", "the", "and", "for", "from", "with",
            "that", "this", "these", "those", "into", "about", "called", "name",
            "tell", "explain", "describe", "define", "please", "give", "show",
            "capital", "planet", "fictional", "imaginary", "made",
        }
        query_terms = {
            token.casefold() for token in re.findall(r"[a-zA-Z]{3,}", retrieval_query)
            if token.casefold() not in stop_words
        }
        best_card_text = self.focused_texts[self.cards.index(best_card)]
        best_card_terms = {
            token.casefold() for token in re.findall(r"[a-zA-Z]{3,}", best_card_text)
        }
        title_terms = {
            token.casefold() for token in re.findall(r"[a-zA-Z]{3,}", str(best_card.get("title", "")))
        }
        anchor_terms = query_terms & best_card_terms
        # One exact match is sufficient when it names the lesson itself (e.g. "chemistry").
        # Otherwise require two independent anchors; generic overlaps such as "capital"
        # must not turn an unrelated named-entity question into a false answer.
        has_lexical_anchor = bool(anchor_terms) and (
            len(anchor_terms) >= 2 or bool(anchor_terms & title_terms)
        )

        exam_specific = any(term in query.casefold() for term in EXAM_TERMS) or bool(
            re.search(r"\b(IGCSE|GCSE|A level|AS level|IBDP|9618|9702|9709|9701)\b", query, re.I)
        )
        if exam_specific:
            try:
                from src.knowledge_base import EducationalKnowledgeBase
                kb = EducationalKnowledgeBase()
                # Search broadly: a learner's country or shorthand profile label must not
                # hide a globally applicable awarding-body source from the local registry.
                official = kb.search(query, top_k=3)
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

        runner_up_score = ranked[1][0] if len(ranked) > 1 else 0.0
        ambiguous_match = (best_score - runner_up_score) < 0.008 and raw_similarity < 0.16
        if best_score >= 0.105 and raw_similarity >= 0.085 and not ambiguous_match and has_lexical_anchor:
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
            "answer": "I couldn't find a close enough answer in the offline learning library. I won't guess. Try adding the subject, topic or key term, or split a multi-part question into smaller questions. The library covers study skills, mathematics, physics, chemistry, biology, computer science, data science, research, English and digital literacy. You can also suggest a topic for the next EduBridge knowledge update.",
            "intent": predicted_intent,
            "intent_confidence": round(intent_confidence, 3),
            "score": round(best_score, 3),
            "sources": [],
            "runtime": "local_only",
        }
