"""Shared word matching for retrieval and the offline answer check.

No question-specific rules. Matching is stem and prefix only, so
"approve" covers "approval" and "laptops" covers "laptop".
"""

from __future__ import annotations

STOPWORDS = {
    "the", "and", "for", "what", "how", "who", "when", "where", "which", "does", "did",
    "are", "is", "was", "can", "you", "your", "from", "with", "that", "this", "these",
    "those", "into", "about", "its", "not", "any", "all", "must", "get", "should", "would",
    "could", "will", "there", "their", "they", "them", "has", "have", "been", "being",
    "of", "on", "in", "to", "at", "by", "or", "an", "be", "do", "my", "me", "it", "many",
    # Question frames ("how long", "how soon") are not document terms.
    "long", "soon", "often", "much", "quickly", "early", "fast",
}

_SUFFIXES = ("ation", "tion", "ing", "ers", "er", "ed", "es", "s")


def stem(word: str) -> str:
    w = word.lower().strip("?.,:;!'\"()[]")
    w = w.replace(",", "")
    if not w or any(ch.isdigit() for ch in w):
        return w
    for suffix in _SUFFIXES:
        if len(w) - len(suffix) >= 4 and w.endswith(suffix):
            return w[: -len(suffix)]
    return w


def content_terms(text: str) -> list[str]:
    seen: list[str] = []
    for raw in text.lower().split():
        token = raw.strip("?.,:;!'\"()[]")
        if len(token) <= 2 or token in STOPWORDS:
            continue
        if token not in seen:
            seen.append(token)
    return seen


def term_in(term: str, text: str) -> bool:
    """True when term occurs in text, allowing a suffix such as approve/approval."""
    needle = stem(term)
    if len(needle) <= 2:
        return False
    hay = text.lower().replace(",", "")
    if needle in hay:
        return True
    for raw in hay.split():
        token = stem(raw.strip("?.,:;!'\"()[]"))
        if len(token) < 4:
            continue
        if token == needle or token.startswith(needle) or needle.startswith(token):
            return True
        # repay/repaid: a shared stem, but not sing/singapore.
        shared = 0
        for left, right in zip(token, needle):
            if left != right:
                break
            shared += 1
        if shared >= 4 and abs(len(token) - len(needle)) <= 2:
            return True
    return False


def coverage(question: str, text: str) -> float:
    terms = content_terms(question)
    if not terms:
        return 0.0
    return sum(1 for term in terms if term_in(term, text)) / len(terms)
