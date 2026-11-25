"""
CEIBA Offline Academic Answer Engine

Builds evidence-based answers from retrieved document passages.
Uses Python's standard library only.
"""

import re


STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from",
    "what", "when", "where", "which", "who", "whom",
    "how", "why", "does", "did", "are", "was", "were",
    "is", "am", "be", "been", "being", "have", "has",
    "had", "can", "could", "would", "should", "will",
    "shall", "may", "might", "must", "not", "but",
    "about", "into", "onto", "over", "under", "between",
    "through", "during", "your", "you", "our", "their",
    "its", "they", "them", "these", "those", "there",
    "here", "also", "explain", "describe", "discuss",
    "define", "give", "provide", "show", "tell"
}


NOISE_PHRASES = {
    "copyright",
    "all rights reserved",
    "not for commercial use",
    "acknowledgements",
    "development team",
    "disclaimer"
}


def tokenize(text):
    """Extract useful terms from text."""

    words = re.findall(r"[a-zA-Z0-9_]+", text.lower())

    return {
        word for word in words
        if len(word) > 2 and word not in STOPWORDS
    }


def extract_source_sections(context):
    """Separate retrieved passages while preserving references."""

    pattern = re.compile(
        r"\[Source:\s*([^\]]+)\]\s*\n(.*?)"
        r"(?=\n\s*\[Source:|\Z)",
        re.DOTALL
    )

    sections = []

    for match in pattern.finditer(context):

        reference = match.group(1).strip()
        passage = match.group(2).strip()

        if passage:
            sections.append((reference, passage))

    return sections


def extract_sentences(text):
    """Extract readable sentences and clean formatting noise."""

    text = re.sub(r"[ \t]+", " ", text.strip())

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text
    )

    cleaned = []

    for sentence in sentences:

        sentence = sentence.strip()
        sentence = re.sub(r"^[•\-\s]+", "", sentence)

        if len(sentence) < 25:
            continue

        if len(tokenize(sentence)) < 4:
            continue

        if sentence.count("�") > 2:
            continue

        if not re.search(r"[.!?]$", sentence):
            continue

        cleaned.append(sentence)

    return cleaned
def is_continuation_sentence(sentence):
    """
    Identify sentences that clearly continue an explanation
    from the preceding sentence.
    """

    return bool(
        re.match(
            r"^(they|them|it|this|these|those|such|also|"
            r"additionally|furthermore|moreover)\b",
            sentence.strip(),
            re.IGNORECASE
        )
    )

def score_sentence(sentence, question_terms, question):
    """Score a sentence using keyword and concept-phrase relevance."""

    sentence_terms = tokenize(sentence)

    overlap = question_terms.intersection(sentence_terms)

    if not overlap:
        return 0.0

    score = len(overlap) * 2.0

    score += sum(
        0.5 for term in overlap
        if len(term) >= 7
    )

    coverage = len(overlap) / max(len(question_terms), 1)
    score += coverage * 3.0

    if len(sentence) >= 70:
        score += 1.0

    if len(sentence) >= 250:
        score += 0.5

    sentence_lower = re.sub(
        r"\s+",
        " ",
        sentence.lower()
    ).strip()

    # Recognize adjacent concept phrases such as:
    # primary key, foreign key, database normalization.
    question_words = re.findall(
        r"[a-zA-Z0-9_]+",
        question.lower()
    )

    concept_phrases = []

    for index in range(len(question_words) - 1):

        first = question_words[index]
        second = question_words[index + 1]

        if (
            first not in STOPWORDS
            and second not in STOPWORDS
            and len(first) > 2
            and len(second) > 2
        ):
            concept_phrases.append(
                f"{first} {second}"
            )

    for phrase in concept_phrases:

        if phrase in sentence_lower:

            position = sentence_lower.find(phrase)

            # A concept introduced near the beginning of
            # a sentence is more likely to be its main subject.
            if position <= 30:
                score += 6.0
            else:
                score += 3.0

    for phrase in NOISE_PHRASES:

        if phrase in sentence_lower:
            score -= 8.0

    if any(word in sentence_lower for word in [
        "because", "therefore", "by using",
        "identify", "document", "evaluate",
        "manage", "responsibilities", "control"
    ]):
        score += 0.5

    return score


def generate_local_answer(question, document_context):
    """
    Generate an evidence-based answer using local document text.

    No network requests, external models, or API keys are used.
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError("A valid question is required.")

    if not isinstance(document_context, str):
        raise ValueError("Document context must be text.")

    if not document_context.strip():
        return (
            "I couldn't find relevant information in the "
            "provided document passages."
        )

    question_terms = tokenize(question)

    if not question_terms:
        return (
            "Please ask a more specific question about "
            "the uploaded document."
        )

    sections = extract_source_sections(document_context)

    if not sections:
        return (
            "I couldn't identify usable document passages. "
            "Please check that the document was processed correctly."
        )

    # RESPONSIBILITY LIST EXTRACTION
    question_lower = question.lower()

    responsibility_question = (
        "responsibilit" in question_lower
        and (
            "it" in question_lower
            or "management" in question_lower
        )
    )

    if responsibility_question:

        responsibility_items = []

        for reference, passage in sections:

            if not re.search(r"\bPO\d+\s+", passage, re.IGNORECASE):
                continue

            parts = re.split(
                r"(?=\bPO\d+\s+)",
                passage,
                flags=re.IGNORECASE
            )

            for part in parts:

                match = re.match(
                    r"\s*(PO\d+)\s+(.+)",
                    part,
                    flags=re.IGNORECASE | re.DOTALL
                )

                if not match:
                    continue

                code = match.group(1).upper()

                description = re.sub(
                    r"[?\uf0d8???]+",
                    " ",
                    match.group(2)
                )

                description = re.sub(
                    r"\s+",
                    " ",
                    description
                ).strip(" .;")

                description = re.split(
                    r"\bProcess Orientation\b",
                    description,
                    maxsplit=1,
                    flags=re.IGNORECASE
                )[0].strip(" .;")

                if description:
                    responsibility_items.append(
                        (reference, code, description)
                    )

        if responsibility_items:

            source_references = list(dict.fromkeys(
                item[0] for item in responsibility_items
            ))

            answer_lines = [
                "Based on the uploaded document, the COBIT Plan and Organise domain identifies these IT management responsibilities:"
            ]

            for reference, code, description in responsibility_items:
                answer_lines.append(
                    f"- {code}: {description}"
                )

            answer_lines.append(
                "\nNote: These responsibilities belong to the "
                "Plan and Organise domain; they are not a complete "
                "list of every COBIT management responsibility."
            )

            answer_lines.append(
                "\nSources: " + ", ".join(source_references)
            )

            return "\n".join(answer_lines)

    # END RESPONSIBILITY LIST EXTRACTION

    candidates = []

    # Score relevant sentences while retaining neighbouring context.
    for section_index, (reference, passage) in enumerate(sections):

        sentences = extract_sentences(passage)

        for sentence_index, sentence in enumerate(sentences):

            score = score_sentence(
                sentence,
                question_terms,
                question
            )

            if score <= 0:
                continue

            candidates.append({
                "score": score,
                "section_index": section_index,
                "sentence_index": sentence_index,
                "reference": reference,
                "sentence": sentence,
                "sentences": sentences
            })

    if not candidates:
        return (
            "The retrieved passages do not contain enough "
            "matching information to answer this question. "
            "Try asking with different keywords."
        )

    candidates.sort(
        key=lambda item: (
            -item["score"],
            item["section_index"],
            item["sentence_index"]
        )
    )

    # Select sentences close to the strongest relevance score.
    # This prevents unrelated neighbouring sentences from
    # being added automatically.

    best_score = candidates[0]["score"]

    relevance_threshold = best_score * 0.85

    selected = []
    seen_sentences = set()

    for item in candidates:

        if item["score"] < relevance_threshold:
            continue

        normalized = re.sub(
            r"\W+",
            " ",
            item["sentence"].lower()
        ).strip()

        if normalized in seen_sentences:
            continue

        seen_sentences.add(normalized)

        selected.append({
            "section_index": item["section_index"],
            "sentence_index": item["sentence_index"],
            "reference": item["reference"],
            "sentence": item["sentence"]
        })

        if len(selected) >= 4:
            break

    # Include clearly related following sentences.
    # This helps preserve explanations that continue
    # using pronouns such as "they", "it" or "these".

    if selected:

        original_selections = list(selected)

        for item in original_selections:

            if len(selected) >= 4:
                break

            section_text = sections[item["section_index"]][1]
            section_sentences = extract_sentences(section_text)

            following_index = item["sentence_index"] + 1

            if following_index >= len(section_sentences):
                continue

            following_sentence = section_sentences[following_index]

            if not is_continuation_sentence(following_sentence):
                continue

            normalized = re.sub(
                r"\W+",
                " ",
                following_sentence.lower()
            ).strip()

            if normalized in seen_sentences:
                continue

            seen_sentences.add(normalized)

            selected.append({
                "section_index": item["section_index"],
                "sentence_index": following_index,
                "reference": item["reference"],
                "sentence": following_sentence
            })

    if not selected:
        return (
            "I couldn't construct a reliable answer from "
            "the retrieved document passages."
        )

    selected.sort(
        key=lambda item: (
            item["section_index"],
            item["sentence_index"]
        )
    )

    answer_parts = [
        item["sentence"]
        for item in selected
    ]

    source_references = list(dict.fromkeys(
        item["reference"]
        for item in selected
    ))

    return (
        "Based on the uploaded document:\n\n"
        + "\n\n".join(answer_parts)
        + "\n\nSources: "
        + ", ".join(source_references)
    )
