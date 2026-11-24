"""
CEIBA Context Intelligence Engine

Provides conversation awareness, topic detection,
contextual retrieval and lightweight summaries.
"""

import re


TOPIC_KEYWORDS = {
    "identity": [
        "what is your name",
        "what's your name",
        "who are you",
        "introduce yourself",
        "what can you do",
        "are you an ai",
        "who created you",
        "what is ceiba",
        "tell me about yourself"
    ],

    "programming": [
        "python", "programming", "coding",
        "javascript", "flask", "function",
        "variable", "database", "software",
        "debugging", "algorithm", "api",
        "html", "css", "developer"
    ],

    "cybersecurity": [
        "cybersecurity", "cyber security",
        "security", "network", "firewall",
        "encryption", "malware", "vulnerability",
        "authentication", "penetration testing",
        "digital forensics", "incident response",
        "security monitoring"
    ],

    "academic": [
        "study", "academic", "learning",
        "university", "assignment", "exam",
        "research", "course", "lecture",
        "student", "school"
    ],

    "productivity": [
        "task", "schedule", "planning",
        "organize", "deadline", "project",
        "time management", "daily routine",
        "to do list"
    ]
}


def detect_topic(text):
    """Identify the most relevant topic using phrase matching."""

    if not isinstance(text, str) or not text.strip():
        return "general"

    text = text.lower()
    scores = {}

    for topic, keywords in TOPIC_KEYWORDS.items():
        scores[topic] = sum(
            1 for keyword in keywords
            if re.search(
                r"(?<!\\w)" + re.escape(keyword) + r"(?!\\w)",
                text
            )
        )

    best_topic = max(scores, key=scores.get)

    if scores[best_topic] == 0:
        return "general"

    return best_topic


def get_previous_user_message(history):
    """Retrieve the most recent user message."""

    if not isinstance(history, list):
        return None

    for item in reversed(history):
        if (
            isinstance(item, dict)
            and item.get("role") == "user"
            and isinstance(item.get("content"), str)
        ):
            return item["content"]

    return None


def extract_project_name(history):
    """Retrieve an explicitly mentioned project name."""

    if not isinstance(history, list):
        return None

    patterns = [
        r"my project is called\s+(.+)",
        r"my project name is\s+(.+)",
        r"the project is called\s+(.+)"
    ]

    for item in reversed(history):
        if not isinstance(item, dict):
            continue

        if item.get("role") != "user":
            continue

        content = item.get("content", "")

        if not isinstance(content, str):
            continue

        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)

            if match:
                return match.group(1).strip().rstrip(" .!?")

    return None


def generate_contextual_response(
    message,
    username="User",
    history=None
):
    """Generate a response using available conversation context."""

    if not isinstance(message, str):
        return None

    text = message.lower().strip()

    if not isinstance(history, list):
        history = []

    # Recall an explicitly mentioned project name.
    if any(phrase in text for phrase in [
        "what is my project called",
        "what was my project called",
        "remember my project name",
        "what is the project name"
    ]):

        project_name = extract_project_name(history)

        if project_name:
            return (
                f"Your project is called {project_name}. "
                "You mentioned that earlier in this conversation."
            )

        return (
            "I couldn't find a project name in the available "
            "conversation history."
        )

    # Recognize follow-up questions.
    follow_up_phrases = [
        "explain that further",
        "explain more",
        "tell me more",
        "give me an example",
        "what about that",
        "continue",
        "elaborate",
        "why is that",
        "how does that work"
    ]

    if any(phrase in text for phrase in follow_up_phrases):
        previous_message = get_previous_user_message(history)

        if previous_message:
            topic = detect_topic(previous_message)

            return (
                f"I recognize this as a follow-up to your earlier "
                f"message: '{previous_message}'. "
                f"The discussion is related to {topic}. "
                "My current local engine can identify the context, "
                "but deeper explanations require a generative AI model."
            )

    return None


def summarize_conversation(history):
    """Create a lightweight rule-based conversation summary."""

    if not isinstance(history, list) or not history:
        return "No conversation history is available."

    user_messages = [
        item.get("content", "").strip()
        for item in history
        if isinstance(item, dict)
        and item.get("role") == "user"
        and isinstance(item.get("content"), str)
        and item.get("content").strip()
    ]

    if not user_messages:
        return "No user messages were found in this conversation."

    combined_text = " ".join(user_messages)

    topic = detect_topic(combined_text)
    project_name = extract_project_name(history)
    latest_message = user_messages[-1]

    summary_parts = [
        f"Main topic: {topic}.",
        f"Messages from user: {len(user_messages)}."
    ]

    if project_name:
        summary_parts.append(
            f"Project mentioned: {project_name}."
        )

    summary_parts.append(
        f"Latest discussion point: {latest_message}"
    )

    return " ".join(summary_parts)
