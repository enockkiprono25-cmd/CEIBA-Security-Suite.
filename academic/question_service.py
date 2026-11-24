from extensions import db
from academic.models import (
    AcademicDocument,
    ExtractedQuestion,
)
from academic.question_extractor import extract_questions


def process_document_questions(document_id, user_id):
    """
    Extract and save questions for a document owned by the user.
    """

    document = AcademicDocument.query.filter_by(
        id=document_id,
        user_id=user_id
    ).first()

    if document is None:
        raise ValueError("Academic document not found.")

    if not document.extracted_text:
        raise ValueError("Document has no extracted text.")

    # Do not create duplicates when processing the same document again.
    if document.questions:
        return {
            "status": "already_processed",
            "questions_saved": len(document.questions)
        }

    extracted = extract_questions(document.extracted_text)

    if not extracted:
        return {
            "status": "no_questions_found",
            "questions_saved": 0
        }

    try:
        for item in extracted:
            question = ExtractedQuestion(
                document_id=document.id,
                question_number=item["question_number"],
                question_text=item["question_text"],
                source_page=item["source_page"]
            )

            db.session.add(question)

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return {
        "status": "success",
        "questions_saved": len(extracted)
    }
