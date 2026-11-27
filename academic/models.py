from datetime import datetime, timezone

from extensions import db


def utc_now():
    return datetime.now(timezone.utc)


class AcademicCourse(db.Model):
    __tablename__ = "academic_courses"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    name = db.Column(db.String(150), nullable=False)
    course_code = db.Column(db.String(50), nullable=True)
    description = db.Column(db.String(500), nullable=True)

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    documents = db.relationship(
        "AcademicDocument",
        back_populates="course",
        cascade="all, delete-orphan"
    )


class AcademicDocument(db.Model):
    __tablename__ = "academic_documents"
    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "course_id",
            "file_hash",
            name="uq_academic_document_content_per_course"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    course_id = db.Column(
        db.Integer,
        db.ForeignKey("academic_courses.id"),
        nullable=False,
        index=True
    )
    file_hash = db.Column(
        db.String(64),
        nullable=True
    )


    original_filename = db.Column(
        db.String(255),
        nullable=False
    )

    stored_filename = db.Column(
        db.String(255),
        unique=True,
        nullable=False
    )

    file_type = db.Column(
        db.String(20),
        nullable=False
    )

    extracted_text = db.Column(
        db.Text,
        nullable=True
    )

    processing_status = db.Column(
        db.String(30),
        default="pending",
        nullable=False
    )

    uploaded_at = db.Column(
        db.DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    course = db.relationship(
        "AcademicCourse",
        back_populates="documents"
    )

    questions = db.relationship(
        "ExtractedQuestion",
        back_populates="document",
        cascade="all, delete-orphan"
    )


class ExtractedQuestion(db.Model):
    __tablename__ = "extracted_questions"

    id = db.Column(db.Integer, primary_key=True)

    document_id = db.Column(
        db.Integer,
        db.ForeignKey("academic_documents.id"),
        nullable=False,
        index=True
    )

    question_number = db.Column(
        db.String(30),
        nullable=True
    )

    question_text = db.Column(
        db.Text,
        nullable=False
    )

    topic = db.Column(
        db.String(150),
        nullable=True
    )

    source_page = db.Column(
        db.Integer,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    document = db.relationship(
        "AcademicDocument",
        back_populates="questions"
    )
