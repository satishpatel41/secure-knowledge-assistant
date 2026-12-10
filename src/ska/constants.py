NOT_FOUND_MESSAGE = (
    "I don't have enough information in the knowledge base to answer that question."
)

API_KEY_HEADER = "X-API-Key"

VALID_API_KEYS: dict[str, str] = {
    "hr_key": "hr",
    "finance_key": "finance",
    "general_key": "general",
}

EXCLUDE_FROM_INDEX = {"test_questions_all.md"}