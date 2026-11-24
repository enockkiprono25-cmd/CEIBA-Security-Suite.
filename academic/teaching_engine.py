"""
CEIBA Academic Teaching Engine V1

Organizes extracted academic documents into structured lessons.

Initial pilot:
Fundamentals of Information Security and Requirements.

Uses Python standard library only.
"""

import re


TOPIC_MAP = [
    {
        "title": "Information Security Governance",
        "pages": range(2, 11),
        "keywords": [
            "governance", "corporate governance",
            "strategic alignment", "value delivery",
            "security governance", "risk management",
            "resource management"
        ],
        "explanation": (
            "This topic examines how an organization directs, "
            "controls and oversees information security. "
            "It connects security activities with business "
            "objectives, responsible resource use and risk management."
        )
    },
    {
        "title": "Information Security Management",
        "pages": range(11, 19),
        "keywords": [
            "information security management",
            "security objectives", "security management",
            "responsibilities", "asset classification",
            "access controls", "privacy management",
            "incident response"
        ],
        "explanation": (
            "This topic focuses on putting information security "
            "into practice. It covers security objectives, "
            "management responsibilities, asset protection, "
            "access control, privacy and incident handling."
        )
    },
    {
        "title": "Cloud Security and Privacy",
        "pages": range(19, 25),
        "keywords": [
            "cloud", "cloud security", "cloud privacy",
            "data breach", "data loss", "data ownership",
            "data location", "data migration",
            "data permanency", "cloud service provider"
        ],
        "explanation": (
            "This topic examines security and privacy concerns "
            "when information is stored or processed using "
            "cloud services. It considers threats, safeguards, "
            "data ownership and provider selection."
        )
    },
    {
        "title": "Security Exposures and Threats",
        "pages": range(25, 31),
        "keywords": [
            "security exposures", "logical access",
            "social engineering", "remote access",
            "wireless security", "wireless threats",
            "technical exposures"
        ],
        "explanation": (
            "This topic explores weaknesses and threats that "
            "can affect information systems, including technical "
            "exposures, social engineering, remote access risks "
            "and wireless security threats."
        )
    },
    {
        "title": "Internet Threats and Security",
        "pages": range(31, 37),
        "keywords": [
            "internet threats", "network attacks",
            "passive attacks", "active attacks",
            "threat impact", "causal factors",
            "eavesdropping", "phishing", "denial of service"
        ],
        "explanation": (
            "This topic examines passive and active network "
            "attacks, their possible consequences and factors "
            "that contribute to Internet security incidents."
        )
    }
]


ASSIGNMENT_PAGES = range(38, 41)


def extract_pages(document_text):
    """Extract page contents while preserving page numbers."""

    if not isinstance(document_text, str):
        return {}

    pages = {}

    matches = list(re.finditer(
        r"^\[PAGE\s+(\d+)\]\s*$",
        document_text,
        re.MULTILINE | re.IGNORECASE
    ))

    for index, match in enumerate(matches):

        page_number = int(match.group(1))
        start = match.end()

        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(document_text)
        )

        content = document_text[start:end].strip()

        pages[page_number] = content

    return pages


def clean_lines(text):
    """Remove empty lines and simple slide formatting noise."""

    results = []

    for line in text.splitlines():

        line = line.strip()

        line = re.sub(r"^[◼❑•▪]+\s*", "", line)

        line = re.sub(r"\s+", " ", line)

        if len(line) < 8:
            continue

        if re.fullmatch(r"\d+", line):
            continue

        if line not in results:
            results.append(line)

    return results


def detect_whole_unit_request(question):
    """Identify requests for a complete lesson."""

    question = question.lower()

    patterns = [
        r"\bexplain\s+(the\s+)?whole\s+unit\b",
        r"\bteach\s+(me\s+)?(the\s+)?whole\s+unit\b",
        r"\bexplain\s+(the\s+)?entire\s+unit\b",
        r"\bteach\s+(me\s+)?(the\s+)?entire\s+unit\b",
        r"\bexplain\s+(this\s+)?unit\b",
        r"\bteach\s+(me\s+)?(this\s+)?unit\b",
        r"\bsummarize\s+(this\s+)?unit\b",
        r"\bsummarise\s+(this\s+)?unit\b",
        r"\boverview\s+of\s+(this\s+)?unit\b",
        r"\bhelp\s+me\s+understand\s+(this\s+)?unit\b"
    ]

    return any(re.search(pattern, question) for pattern in patterns)


def detect_assignment_request(question):
    """Identify requests specifically about the assignment."""

    question = question.lower()

    terms = [
        "assignment",
        "data protection principles",
        "right to be forgotten",
        "personal data",
        "data protection directive",
        "right of access to personal data"
    ]

    return any(term in question for term in terms)


def identify_topics(question):
    """Find lecture topics matching the student's question."""

    question = question.lower()

    matches = []

    for topic in TOPIC_MAP:

        score = 0

        for keyword in topic["keywords"]:

            if keyword in question:
                score += 3 if " " in keyword else 1

        if score:
            matches.append((score, topic))

    matches.sort(key=lambda item: -item[0])

    return [topic for score, topic in matches]


def format_topic_content(topic, pages):
    """Create a structured evidence-based topic explanation."""

    lines = []

    for page_number in topic["pages"]:

        content = pages.get(page_number, "")

        if not content:
            continue

        page_lines = clean_lines(content)

        if not page_lines:
            continue

        lines.append((page_number, page_lines))

    if not lines:
        return ""

    output = [
        topic["title"],
        "-" * len(topic["title"]),
        "",
        "What this topic is about:",
        topic["explanation"],
        "",
        "Important information from your lecture:"
    ]

    selected_pages = []

    for page_number, page_lines in lines:

        useful_lines = page_lines[:4]

        if not useful_lines:
            continue

        selected_pages.append(str(page_number))

        output.append(f"\nPage {page_number}:")

        for line in useful_lines:
            output.append(f"- {line}")

    output.extend([
        "",
        "Understanding the topic:",
        (
            "The points above are taken from your uploaded lecture. "
            "Study how the concepts relate to one another rather "
            "than memorizing isolated definitions."
        )
    ])

    if selected_pages:
        output.extend([
            "",
            "Sources: " + ", ".join(
                f"PAGE {page}" for page in selected_pages
            )
        ])

    return "\n".join(output)


def teach_whole_unit(document_text):
    """Generate a structured overview of the complete lecture."""

    pages = extract_pages(document_text)

    if not pages:
        return "I couldn't identify page references in this document."

    output = [
        "CEIBA — COMPLETE UNIT TEACHING GUIDE",
        "=" * 42,
        "",
        "Unit: Fundamentals of Information Security and Requirements",
        "",
        "This lesson is organized into five major topics "
        "identified from your uploaded lecture.",
        "",
        "LEARNING STRUCTURE"
    ]

    for number, topic in enumerate(TOPIC_MAP, start=1):

        output.extend([
            "",
            f"TOPIC {number}: {topic['title']}",
            f"Lecture pages: {min(topic['pages'])}–{max(topic['pages'])}",
            topic["explanation"]
        ])

    output.extend([
        "",
        "=" * 42,
        "DETAILED TOPIC NOTES",
        "=" * 42
    ])

    for number, topic in enumerate(TOPIC_MAP, start=1):

        output.extend([
            "",
            f"TOPIC {number}",
            "",
            format_topic_content(topic, pages)
        ])

    output.extend([
        "",
        "=" * 42,
        "IMPORTANT STUDY NOTE",
        "=" * 42,
        (
            "The lecture content is presented separately from "
            "the assignment questions. Pages 38–40 contain "
            "Privacy and Data Protection assignment material."
        ),
        "",
        "Sources: PAGE 2–36"
    ])

    return "\n".join(output)


def teach_assignment(document_text):
    """Present assignment content separately from lecture teaching."""

    pages = extract_pages(document_text)

    output = [
        "CEIBA — PRIVACY AND DATA PROTECTION ASSIGNMENT",
        "=" * 48,
        ""
    ]

    found = False

    for page_number in ASSIGNMENT_PAGES:

        content = pages.get(page_number, "")

        if not content:
            continue

        found = True

        output.extend([
            f"PAGE {page_number}",
            *clean_lines(content),
            ""
        ])

    if not found:
        return "No assignment content was found on pages 38–40."

    output.extend([
        "Note: These are extracted assignment instructions "
        "and questions, not automatically verified answers.",
        "",
        "Sources: PAGE 38–40"
    ])

    return "\n".join(output)


def answer_teaching_request(document_text, question):
    """
    Main entry point for CEIBA Teaching Engine V1.

    Returns a structured lesson for supported requests.
    """

    if not isinstance(question, str) or not question.strip():
        return "Please enter a question about your uploaded document."

    if not isinstance(document_text, str) or not document_text.strip():
        return "This document does not contain readable extracted text."

    if detect_assignment_request(question):
        return teach_assignment(document_text)

    if detect_whole_unit_request(question):
        return teach_whole_unit(document_text)

    pages = extract_pages(document_text)

    topics = identify_topics(question)

    if topics:

        return "\n\n".join(
            format_topic_content(topic, pages)
            for topic in topics
        )

    return (
        "I couldn't confidently identify the topic you want "
        "to study. Try asking about Information Security "
        "Governance, Information Security Management, "
        "Cloud Security and Privacy, Security Exposures "
        "and Threats, or Internet Threats and Security."
    )
