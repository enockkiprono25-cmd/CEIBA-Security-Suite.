import re


QUESTION_PATTERN = re.compile(
    r"^\s*(?:Question\s+|Q\s*)?(\d{1,3})\s*[.)\:]\s+(.+)",
    re.IGNORECASE
)

PAGE_PATTERN = re.compile(
    r"^\[PAGE\s+(\d+)\]\s*$",
    re.IGNORECASE
)


def extract_questions(document_text):
    """
    Identify numbered questions in extracted document text.

    Returns question text, question number, and source page.
    Results require human review before being treated as confirmed.
    """

    if not isinstance(document_text, str):
        raise ValueError("Document text must be a string.")

    questions = []
    current_page = None
    current_question = None

    def save_question():
        if current_question:
            text = "\n".join(current_question["lines"]).strip()

            if text:
                questions.append({
                    "question_number": current_question["number"],
                    "question_text": text,
                    "source_page": current_question["page"]
                })

    for line in document_text.splitlines():

        page_match = PAGE_PATTERN.match(line.strip())

        if page_match:
            current_page = int(page_match.group(1))
            continue

        question_match = QUESTION_PATTERN.match(line)

        if question_match:
            save_question()

            current_question = {
                "number": question_match.group(1),
                "page": current_page,
                "lines": [question_match.group(2).strip()]
            }

        elif current_question and line.strip():
            current_question["lines"].append(line.strip())

    save_question()

    return questions
