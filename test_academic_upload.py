import os
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from flask import g

os.environ.setdefault("CEIBA_SECRET_KEY", "test-only-secret-for-academic-upload-tests")

import app as ceiba_app
from extensions import db
from models import User
from academic.models import AcademicCourse, AcademicDocument


class AcademicUploadTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.upload_directory = tempfile.TemporaryDirectory()

        ceiba_app.app.config.update(
            TESTING=True,
            SECRET_KEY="test-only-secret",
            SQLALCHEMY_DATABASE_URI="sqlite://",
            SQLALCHEMY_TRACK_MODIFICATIONS=False,
            UPLOAD_FOLDER=cls.upload_directory.name,
            WTF_CSRF_ENABLED=False,
        )

        cls.app = ceiba_app.app
        cls.client = cls.app.test_client()

    @classmethod
    def tearDownClass(cls):
        cls.upload_directory.cleanup()

    def setUp(self):
        self.context = self.app.app_context()
        self.context.push()

        db.drop_all()
        db.create_all()

        self.user = User(
            username="student1",
            email="student1@example.com",
            password="test-password",
        )
        db.session.add(self.user)
        db.session.commit()

        self.course = AcademicCourse(
            user_id=self.user.id,
            name="Data Mining and Warehousing",
            course_code="COSF 221",
        )
        db.session.add(self.course)
        db.session.commit()

        self.user_id = self.user.id
        self.course_id = self.course.id

        self.login_as(self.user_id)

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def login_as(self, user_id):
        with self.client.session_transaction() as session:
            session["_user_id"] = str(user_id)
            session["_fresh"] = True

        # Clear Flask-Login's cached user between simulated logins.
        g.pop("_login_user", None)

    def upload(self, content, filename="lecture_notes.pdf", course_id=None):
        return self.client.post(
            "/academic/upload",
            data={
                "course_id": str(course_id or self.course.id),
                "document": (
                    BytesIO(content),
                    filename,
                ),
            },
            content_type="multipart/form-data",
            follow_redirects=False,
        )

    def mock_processing(self):
        return (
            patch.object(
                ceiba_app,
                "extract_text",
                return_value="Sample lecture notes content.",
            ),
            patch.object(
                ceiba_app,
                "process_document_questions",
                return_value={"questions_saved": 0},
            ),
        )

    def test_first_upload_saves_document_and_file(self):
        content = b"sample PDF content"

        extract_mock, questions_mock = self.mock_processing()

        with extract_mock as extract, questions_mock as questions:
            response = self.upload(content)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(AcademicDocument.query.count(), 1)

        document = AcademicDocument.query.one()

        self.assertEqual(document.file_hash is not None, True)
        self.assertEqual(len(document.file_hash), 64)
        self.assertTrue(
            (Path(self.upload_directory.name) / str(self.user.id)
             / document.stored_filename).exists()
        )

        extract.assert_called_once()
        questions.assert_called_once()

    def test_duplicate_upload_to_same_course_is_rejected(self):
        content = b"same lecture notes content"

        extract_mock, questions_mock = self.mock_processing()

        with extract_mock as extract, questions_mock as questions:
            first_response = self.upload(
                content,
                filename="lecture_notes.pdf",
            )

            second_response = self.upload(
                content,
                filename="renamed_lecture_notes.pdf",
            )

        self.assertEqual(first_response.status_code, 302)
        self.assertEqual(second_response.status_code, 302)
        self.assertEqual(AcademicDocument.query.count(), 1)
        self.assertEqual(extract.call_count, 1)
        self.assertEqual(questions.call_count, 1)

    def test_same_content_can_be_uploaded_by_another_user(self):
        content = b"lecture notes uploaded by two students"

        second_user = User(
            username="student2",
            email="student2@example.com",
            password="test-password",
        )
        db.session.add(second_user)
        db.session.commit()

        second_course = AcademicCourse(
            user_id=second_user.id,
            name="Data Mining and Warehousing",
            course_code="COSF 221",
        )
        db.session.add(second_course)
        db.session.commit()

        extract_mock, questions_mock = self.mock_processing()

        second_user_id = second_user.id
        second_course_id = second_course.id

        with extract_mock as extract, questions_mock as questions:
            first_response = self.upload(content)

            db.session.remove()

            self.login_as(second_user_id)

            second_response = self.upload(
                content,
                course_id=second_course_id,
            )

        self.assertEqual(first_response.status_code, 302)
        self.assertEqual(second_response.status_code, 302)
        self.assertEqual(AcademicDocument.query.count(), 2)
        self.assertEqual(extract.call_count, 2)
        self.assertEqual(questions.call_count, 2)


    def test_same_content_can_be_uploaded_to_different_courses(self):
        content = b"same lecture notes in two different courses"

        second_course = AcademicCourse(
            user_id=self.user_id,
            name="System Analysis and Design",
            course_code="COSF 225",
        )
        db.session.add(second_course)
        db.session.commit()

        second_course_id = second_course.id

        extract_mock, questions_mock = self.mock_processing()

        with extract_mock as extract, questions_mock as questions:
            first_response = self.upload(content)

            second_response = self.upload(
                content,
                course_id=second_course_id,
            )

        self.assertEqual(first_response.status_code, 302)
        self.assertEqual(second_response.status_code, 302)
        self.assertEqual(AcademicDocument.query.count(), 2)
        self.assertEqual(extract.call_count, 2)
        self.assertEqual(questions.call_count, 2)


if __name__ == "__main__":
    unittest.main()
