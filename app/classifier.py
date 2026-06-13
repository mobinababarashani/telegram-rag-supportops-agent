def classify_category(message: str) -> str:
    text = message.lower()

    if any(word in text for word in ["refund", "money back", "cancel"]):
        return "refund"

    if any(word in text for word in ["invoice", "payment", "billing", "charged", "card"]):
        return "billing"

    if any(word in text for word in ["password", "email", "login", "account"]):
        return "account"

    if any(word in text for word in ["dashboard", "api", "error", "bug", "not working"]):
        return "technical"

    if any(word in text for word in ["shipping", "package", "delivery", "tracking"]):
        return "shipping"

    return "general"


def detect_urgency(message: str, category: str) -> str:
    text = message.lower()

    high_urgency_words = [
        "urgent",
        "angry",
        "lawsuit",
        "fraud",
        "charged twice",
        "can't access",
        "cannot access",
        "production down",
        "hacked",
    ]

    if any(word in text for word in high_urgency_words):
        return "high"

    if category in ["refund", "billing", "account"]:
        return "medium"

    return "low"