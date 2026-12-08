"""Small, testable helpers for subject catalogue filtering."""
from __future__ import annotations

import re


def matches_subject_family(subject: str, terms: list[str]) -> bool:
    """Match a subject to family terms without accidental partial-word matches.

    Most catalogue terms intentionally use substring matching (for example,
    "Math" in "Mathematics"). The short term "Art" is word-boundary matched
    so it does not classify "Artificial Intelligence" as an arts subject, while recognising "Fine Arts".
    """
    value = str(subject).casefold()
    for term in terms:
        normalized_term = str(term).casefold()
        if normalized_term == "art":
            if re.search(r"\barts?\b", value):
                return True
        elif normalized_term in value:
            return True
    return False
