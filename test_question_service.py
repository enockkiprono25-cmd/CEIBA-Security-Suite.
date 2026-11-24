import unittest

from flask import Flask

from extensions import db
from models import User
from academic.models import AcademicCourse, AcademicDocument, ExtractedQuestion
from academic.question_service import process_document_questions


class QuestionServiceTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = Flask(__name__)

        cls.app.config.update(
            TESTING=True,
            SECRET_KEY="test-only-key",
            SQLALCHEMY_DATABASE_URI="sqlite://",
            SQLALCHEMY_TRACK_MODIFICATIONS=False
        )

        db.init_app(cls.app)

    def setUp(self):
        self.context = self.app.app_context()
        self.context.push()

        db.drop_all()
        db.create_all()

        self.user = User(
            username="student_one",
            email="student_one@example.test",
            password="test-password"
        )

        self.other_user = User(
            username="student_two",
            email="student_two@example.test",
            password="test-password"
        )

        db.session.add_all([self.user, self.other_user])
        db.session.commit()

        self.course = AcademicCourse(
            user_id=self.user.id,
            name="Computer Security",
            course_code="COSF"
        )

        db.session.add(self.course)
        db.session.commit()

        self.document = AcademicDocument(
            user_id=self.user.id,
            course_id=self.course.id,
            original_filename="past_paper.pdf",
            stored_filename="test-document.pdf",
            file_type=".pdf",
            extracted_text=(
                "[PAGE 1]\n"
                "1. Define encryption.\n"
                "2. Explain authentication.\n"
                "[PAGE 2]\n"
                "3. Define network security."
            ),
            processing_status="completed"
        )

        db.session.add(self.document)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def test_saves_extracted_questions(self):
        result = process_document_questions(
            self.document.id,
            self.user.id
        )

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["questions_saved"], 3)

        saved = ExtractedQuestion.query.filter_by(
            document_id=self.document.id
        ).all()

        self.assertEqual(len(saved), 3)

    def test_prevents_duplicate_extraction(self):
        process_document_questions(
            self.document.id,
            self.user.id
        )

        result = process_document_questions(
            self.document.id,
            self.user.id
        )

        self.assertEqual(result["status"], "already_processed")
        self.assertEqual(
            ExtractedQuestion.query.count(),
            3
        )

    def test_rejects_another_users_document(self):
        with self.assertRaises(ValueError):
            process_document_questions(
                self.document.id,
                self.other_user.id
            )

        self.assertEqual(ExtractedQuestion.query.count(), 0)

    def test_rejects_document_without_extracted_text(self):
        self.document.extracted_text = None
        db.session.commit()

        with self.assertRaises(ValueError):
            process_document_questions(
                self.document.id,
                self.user.id
            )

        self.assertEqual(ExtractedQuestion.query.count(), 0)

    def test_handles_documents_without_questions(self):
        self.document.extracted_text = (
            "[PAGE 1]\nThese are lecture notes without questions."
        )
        db.session.commit()

        result = process_document_questions(
            self.document.id,
            self.user.id
        )

        self.assertEqual(result["status"], "no_questions_found")
        self.assertEqual(result["questions_saved"], 0)


if __name__ == "__main__":
    unittest.main()
