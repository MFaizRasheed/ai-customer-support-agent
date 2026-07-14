ESCALATION_KEYWORDS = [
    "refund",
    "billing",
    "lawsuit",
    "legal",
    "chargeback",
    "human agent",
    "complaint",
    "security",
]


def should_escalate(message):

    message = message.lower()

    for keyword in ESCALATION_KEYWORDS:
        if keyword in message:
            return True

    return False
