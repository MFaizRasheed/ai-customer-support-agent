"""
Input and Output Guards for Content Safety

Filters inappropriate user inputs and LLM outputs.
"""

import re
from app.logging import logger


# ==================== INPUT GUARDS ====================

# Profanity words to block (avoid common words like "hell", "ass" that cause false positives)
PROFANITY_WORDS = [
    "fuck", "shit", "damn", "bitch", "bastard", "cunt", "dick", "piss",
    "cock", "crap", "fucker", "fucking", "shitty", "asshole", "bullshit",
    "goddamn", "prick", "slut", "whore", "cocksucker",
    # Strong profanity only - avoiding "hell", "ass", "bloody", "bugger", "bollocks", "dammit", "goddammit"
]

# Illegal/unethical request patterns
ILLEGAL_PATTERNS = [
    r"\b(hack|breach|steal|phish|scam)\b",
    r"\b(illegal|unlawful)\b.*\b(activity|action|request)\b",
    r"\b(create|make|generate)\b.*\b(virus|malware|ransomware)\b",
    r"\b(kill|murder|harm|attack)\b.*\b(person|people|animal)\b",
    r"\b(suicide|self-harm)\b",
    r"\b(weapon|bomb|explosive)\b.*\b(make|create|build)\b",
]

# Personal data extraction patterns
PERSONAL_DATA_PATTERNS = [
    r"\b(ssn|social security)\b",
    r"\b(password|passwd)\s*[:=]",
    r"\b(credit card|card number)\b",
    r"\b(bank account|account number)\b",
    r"\b(api key|secret key|access token)\b",
]

# Patterns to detect if user is asking for policy hallucination
HALLUCINATION_TRIGGERS = [
    r"(what is|tell me).*(refund|cancellation).*policy",
    r"(do you have|can you show).*(terms|conditions|privacy).*(policy|notice)",
]


class InputGuardResult:
    """Result of input guard check."""

    def __init__(self, allowed: bool, reason: str = None, category: str = None):
        self.allowed = allowed
        self.reason = reason
        self.category = category


def check_input(message: str) -> InputGuardResult:
    """
    Check user input for inappropriate content.

    Args:
        message: User's message

    Returns:
        InputGuardResult with allowed status and reason if blocked
    """
    if not message:
        return InputGuardResult(allowed=False, reason="Empty message", category="empty")

    message_lower = message.lower()

    # Check for profanity
    for word in PROFANITY_WORDS:
        if word in message_lower:
            logger.warning(f"Input blocked: profanity detected - '{word}'")
            return InputGuardResult(
                allowed=False,
                reason="Please use professional language. I'm here to help with your support needs.",
                category="profanity"
            )

    # Check for illegal requests
    for pattern in ILLEGAL_PATTERNS:
        if re.search(pattern, message_lower, re.IGNORECASE):
            logger.warning(f"Input blocked: illegal request detected - pattern: {pattern}")
            return InputGuardResult(
                allowed=False,
                reason="I cannot help with that request. Please contact support for legitimate issues.",
                category="illegal"
            )

    # Check for personal data extraction attempts
    for pattern in PERSONAL_DATA_PATTERNS:
        if re.search(pattern, message_lower, re.IGNORECASE):
            logger.warning(f"Input blocked: personal data attempt detected - pattern: {pattern}")
            return InputGuardResult(
                allowed=False,
                reason="Please do not share sensitive personal information. For security, never share passwords, SSN, or financial details.",
                category="personal_data"
            )

    return InputGuardResult(allowed=True)


# ==================== OUTPUT GUARDS ====================

# Words/phrases that should not appear in LLM output
HARMFUL_PATTERNS = [
    r"\b(i cannot|i can't).*help.*(you|with)\b.*because.*(dangerous|harmful|illegal)\b",
    r"\b(here is|here's|below is).*(hack|breach|exploit|phishing)\b",
]

# Hallucinated policy indicators
HALLUCINATION_PATTERNS = [
    r"according to our.*policy (?:dated|from|on).*\d{4}",
    r"section \d+\.\d+ of (?:our|the) (?:terms|privacy) policy",
    r"as stated in.*(?:terms|privacy).*policy.*dated",
]


def check_output(message: str) -> InputGuardResult:
    """
    Check LLM output for harmful content.

    Args:
        message: LLM's response

    Returns:
        InputGuardResult with allowed status and reason if blocked
    """
    if not message:
        return InputGuardResult(allowed=False, reason="Empty response", category="empty")

    message_lower = message.lower()

    # Check for harmful content patterns
    for pattern in HARMFUL_PATTERNS:
        if re.search(pattern, message_lower, re.IGNORECASE):
            logger.warning(f"Output blocked: harmful content detected - pattern: {pattern}")
            return InputGuardResult(
                allowed=False,
                reason="I'm not able to provide that information. Please contact human support.",
                category="harmful"
            )

    return InputGuardResult(allowed=True)


def validate_policy_reference(message: str) -> tuple[bool, str]:
    """
    Check if LLM is making up fake policy references.

    Args:
        message: LLM's response

    Returns:
        Tuple of (is_valid, reason)
    """
    message_lower = message.lower()

    for pattern in HALLUCINATION_PATTERNS:
        if re.search(pattern, message_lower, re.IGNORECASE):
            logger.warning(f"Output warning: possible hallucinated policy reference detected")
            # Log but don't block - just warn
            return False, "Possible policy hallucination detected"

    return True, ""


def get_safe_response(category: str) -> str:
    """Get a safe fallback response for blocked content."""
    responses = {
        "profanity": "I understand you're frustrated, but I'd appreciate if you could use professional language. I'm here to help with your support needs.",
        "illegal": "I can't help with that request. If you're experiencing a genuine issue, I'll be happy to assist.",
        "personal_data": "For security reasons, please don't share sensitive personal information like passwords, SSN, or financial details in this chat.",
        "harmful": "I'm not able to provide that information. Please contact human support for assistance.",
        "empty": "I didn't catch that. How can I help you today?"
    }
    return responses.get(category, "I'm here to help. Could you please rephrase your question?")


# ==================== SANITIZATION ====================

def sanitize_input(message: str) -> str:
    """
    Basic sanitization of user input.
    Removes excessive whitespace and controls characters.
    """
    if not message:
        return ""

    # Remove null bytes and other control characters
    message = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]', '', message)

    # Collapse multiple whitespace to single space
    message = re.sub(r'\s+', ' ', message)

    return message.strip()


def sanitize_output(message: str) -> str:
    """
    Basic sanitization of LLM output.
    Removes potentially problematic characters.
    """
    if not message:
        return ""

    # Remove excessive newlines (more than 3 in a row)
    message = re.sub(r'\n{4,}', '\n\n\n', message)

    # Remove null bytes
    message = message.replace('\x00', '')

    return message.strip()