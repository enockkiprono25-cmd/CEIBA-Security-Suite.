"""
CEIBA AI Response Engine
Identity-aware local rule-based prototype.
"""

from intelligence.identity import (
    CEIBA_NAME,
    CEIBA_FULL_NAME
)


def generate_response(message, username="User"):
    """Generate a response using CEIBA's configured identity."""

    if not isinstance(message, str):
        return "Please enter a valid text message."

    text = message.strip().lower()

    if not text:
        return "Please enter a message."

    # Greetings
    if any(word in text for word in ["hello", "hi", "hey"]):
        return (
            f"Hello, {username}! I'm {CEIBA_NAME}, "
            "your intelligent assistant. How can I help you today?"
        )

    # Assistant identity
    identity_questions = [
        "who are you",
        "what is your name",
        "what's your name",
        "tell me about yourself",
        "introduce yourself"
    ]

    if any(question in text for question in identity_questions):
        return (
            f"I am {CEIBA_NAME}, which stands for "
            f"{CEIBA_FULL_NAME}. "
            "I am an intelligent assistant designed to support "
            "academic learning, programming, productivity, "
            "and cybersecurity education."
        )

    # Meaning of CEIBA
    if "what does ceiba stand for" in text:
        return (
            f"CEIBA stands for {CEIBA_FULL_NAME}. "
            "It is the identity of this intelligent assistant project."
        )

    # Capabilities
    if any(phrase in text for phrase in [
        "what can you do",
        "your capabilities",
        "your responsibilities"
    ]):
        return (
            "My configured responsibilities include academic assistance, "
            "programming support, study planning, productivity, "
            "cybersecurity education, document organization, "
            "and task coordination. I currently use a local "
            "rule-based response engine; generative AI is not yet connected."
        )

    # Programming
    if any(word in text for word in [
        "python", "programming", "coding"
    ]):
        return (
            "I can help you learn programming concepts, understand Python "
            "code, and troubleshoot errors. Share the code or concept "
            "you are working on."
        )

    # Academic support
    if any(word in text for word in [
        "study", "academic", "learning"
    ]):
        return (
            "I can help organize your learning, explain concepts, "
            "and develop study plans. Tell me the subject you are studying."
        )

    # Cybersecurity
    if any(word in text for word in [
        "cybersecurity", "security", "network"
    ]):
        return (
            "I can help with cybersecurity concepts, defensive security, "
            "network fundamentals, and understanding security events."
        )

    # Default response
    return (
        "I've received your message. My local response engine "
        "currently supports identity, programming, academic assistance, "
        "and cybersecurity topics. More advanced generative AI "
        "capabilities are not yet connected."
    )
