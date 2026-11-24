"""
CEIBA Academic Question Service

Connects uploaded academic documents to CEIBA's
offline intelligence system using ownership-aware retrieval.
"""

from academic.models import AcademicDocument

from academic.teaching_engine_v2 import answer_teaching_request

from academic.document_context import (
    retrieve_relevant_passages
)

from academic.local_answer_engine import (
    generate_local_answer
)


class AcademicQuestionError(Exception):
    """Raised when an academic question cannot be processed."""


def answer_document_question(
    document_id,
    user_id,
    question,
    username="Student",
    history=None
):
    """Answer a question using one user's uploaded document."""

    if not isinstance(question, str) or not question.strip():
        raise AcademicQuestionError(
            "Please enter a valid academic question."
        )

    if len(question) > 4000:
        raise AcademicQuestionError(
            "Your question exceeds the 4000-character limit."
        )

    # Verify document ownership before accessing its contents.
    document = AcademicDocument.query.filter_by(
        id=document_id,
        user_id=user_id
    ).first()

    if document is None:
        raise AcademicQuestionError(
            "Document not found or access denied."
        )

    if document.processing_status != "processed":
        raise AcademicQuestionError(
            "This document has not finished processing."
        )

    if not document.extracted_text:
        raise AcademicQuestionError(
            "No extracted text is available for this document."
        )

    # Answer using CEIBA Teaching Engine V2.
    try:

        reply = answer_teaching_request(
            document.extracted_text,
            question
        )

    except Exception as error:

        raise AcademicQuestionError(
            "The CEIBA teaching engine could not process this question."
        ) from error

    if not isinstance(reply, str) or not reply.strip():
        raise AcademicQuestionError(
            "The CEIBA teaching engine returned an empty response."
        )

    return reply.strip()
