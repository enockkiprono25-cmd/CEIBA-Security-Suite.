import unittest
from unittest.mock import patch

from flask import Flask

from extensions import db
from models import User
from academic.models import AcademicCourse, AcademicDocument
from academic.question_answer_service import (
    answer_document_question,
    AcademicQuestionError
)


class AcademicQuestionAnswerTests(unittest.TestCase):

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
            original_filename="lecture_notes.pdf",
            stored_filename="test-answer-document.pdf",
            file_type="pdf",
            extracted_text=(
                "[PAGE 1]\n"
                "Information security protects "
                "the confidentiality, integrity "
                "and availability of information."
            ),
            processing_status="processed"
        )

        db.session.add(self.document)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    @patch(
        "academic.question_answer_service.can_handle_question",
        return_value=True
    )
    @patch(
        "academic.question_answer_service.answer_teaching_request"
    )
    def test_answers_question_from_owned_document(self, mock_engine, mock_router):
        mock_engine.return_value = (
            "Information security protects "
            "confidentiality, integrity and availability."
        )

        reply = answer_document_question(
            document_id=self.document.id,
            user_id=self.user.id,
            question="What is information security?"
        )

        self.assertIn("confidentiality", reply)
        mock_engine.assert_called_once()

    def test_rejects_another_users_document(self):
        with self.assertRaises(AcademicQuestionError):
            answer_document_question(
                self.document.id,
                self.other_user.id,
                "What is information security?"
            )

    def test_rejects_unprocessed_document(self):
        self.document.processing_status = "pending"
        db.session.commit()

        with self.assertRaises(AcademicQuestionError):
            answer_document_question(
                self.document.id,
                self.user.id,
                "What is information security?"
            )

    def test_rejects_document_without_extracted_text(self):
        self.document.extracted_text = None
        db.session.commit()

        with self.assertRaises(AcademicQuestionError):
            answer_document_question(
                self.document.id,
                self.user.id,
                "What is information security?"
            )

    def test_rejects_empty_question(self):
        with self.assertRaises(AcademicQuestionError):
            answer_document_question(
                self.document.id,
                self.user.id,
                "   "
            )

    def test_rejects_question_over_character_limit(self):
        with self.assertRaises(AcademicQuestionError):
            answer_document_question(
                self.document.id,
                self.user.id,
                "A" * 4001
            )

    @patch(
        "academic.question_answer_service.can_handle_question",
        return_value=True
    )
    @patch(
        "academic.question_answer_service.answer_teaching_request"
    )
    def test_handles_teaching_engine_failure(self, mock_engine, mock_router):
        mock_engine.side_effect = RuntimeError("Test engine failure")

        with self.assertRaises(AcademicQuestionError):
            answer_document_question(
                self.document.id,
                self.user.id,
                "Explain information security."
            )

    @patch(
        "academic.question_answer_service.can_handle_question",
        return_value=True
    )
    @patch(
        "academic.question_answer_service.answer_teaching_request"
    )
    def test_rejects_empty_teaching_engine_response(self, mock_engine, mock_router):
        mock_engine.return_value = "   "

        with self.assertRaises(AcademicQuestionError):
            answer_document_question(
                self.document.id,
                self.user.id,
                "Explain information security."
            )


    @patch(
        "academic.question_answer_service.can_handle_question",
        return_value=False
    )
    @patch(
        "academic.question_answer_service.retrieve_relevant_passages"
    )
    @patch(
        "academic.question_answer_service.generate_local_answer"
    )
    @patch(
        "academic.question_answer_service.answer_teaching_request"
    )
    def test_general_python_question_uses_local_engine(
        self,
        mock_teaching,
        mock_local,
        mock_retrieval,
        mock_router
    ):
        mock_retrieval.return_value = (
            "[Source: PAGE 1]\n"
            "Python functions are reusable blocks of code."
        )

        mock_local.return_value = (
            "Based on the uploaded document: "
            "Python functions are reusable blocks of code. "
            "Sources: PAGE 1"
        )

        reply = answer_document_question(
            self.document.id,
            self.user.id,
            "Explain Python functions."
        )

        self.assertIn("Python functions", reply)
        mock_retrieval.assert_called_once()
        mock_local.assert_called_once()
        mock_teaching.assert_not_called()

    @patch(
        "academic.question_answer_service.can_handle_question",
        return_value=False
    )
    @patch(
        "academic.question_answer_service.retrieve_relevant_passages"
    )
    @patch(
        "academic.question_answer_service.generate_local_answer"
    )
    def test_general_database_question_uses_local_engine(
        self,
        mock_local,
        mock_retrieval,
        mock_router
    ):
        mock_retrieval.return_value = (
            "[Source: PAGE 2]\n"
            "Database normalization reduces data redundancy."
        )

        mock_local.return_value = (
            "Database normalization reduces data redundancy. "
            "Sources: PAGE 2"
        )

        reply = answer_document_question(
            self.document.id,
            self.user.id,
            "Explain database normalization."
        )

        self.assertIn("normalization", reply)
        mock_retrieval.assert_called_once()
        mock_local.assert_called_once()

    @patch(
        "academic.question_answer_service.can_handle_question",
        return_value=False
    )
    @patch(
        "academic.question_answer_service.retrieve_relevant_passages",
        return_value=""
    )
    def test_unsupported_question_returns_insufficient_evidence(
        self,
        mock_retrieval,
        mock_router
    ):
        reply = answer_document_question(
            self.document.id,
            self.user.id,
            "Explain photosynthesis."
        )

        self.assertIn(
            "couldn't find relevant information",
            reply.lower()
        )

        mock_retrieval.assert_called_once()


if __name__ == "__main__":
    unittest.main()
