import uuid
import hashlib

from sqlalchemy.exc import IntegrityError
from pathlib import Path
from datetime import datetime, timezone
from werkzeug.utils import secure_filename

from academic.document_processor import (
    extract_text,
    DocumentProcessingError,
    SUPPORTED_FORMATS
)

from academic.question_service import process_document_questions
from academic.question_answer_service import (
    answer_document_question,
    AcademicQuestionError
)
from intelligence.cloud_engine import CloudEngineError
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from config import Config
from extensions import db, login_manager
from flask_migrate import Migrate
from models import User
from intelligence.conversation_models import (
    Conversation,
    ConversationMessage
)
from flask_wtf.csrf import CSRFProtect

from academic.models import (
    AcademicCourse,
    AcademicDocument,
    ExtractedQuestion
)
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)


app = Flask(__name__)

app.config.from_object(Config)
# Academic document upload configuration
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
# Initialize extensions
db.init_app(app)
def include_migration_object(object, name, type_, reflected, compare_to):
    # Preserve the existing legacy SQLite table.
    if type_ == "table" and reflected and name == "user":
        return False

    return True


migrate = Migrate(
    app,
    db,
    include_object=include_migration_object
)
login_manager.init_app(app)

# Enable CSRF protection
csrf = CSRFProtect()
csrf.init_app(app)

login_manager.login_view = "login"


# Load logged-in user
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Register user
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("Email already registered!")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        new_user = User(
            username=username,
            email=email,
            password=hashed_password
        )

        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful. Please login.")
        return redirect(url_for("login"))

    return render_template("register.html")


# Login user
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):

            login_user(user)

            return redirect(url_for("assistant"))

        flash("Invalid email or password")

    return render_template("login.html")


# User dashboard
@app.route("/dashboard")
@login_required
def dashboard():

    return render_template(
        "dashboard.html",
        user=current_user
    )
# Academic Centre
@app.route("/academic", methods=["GET", "POST"])
@login_required
def academic_centre():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        course_code = request.form.get("course_code", "").strip()
        description = request.form.get("description", "").strip()

        if not name:
            flash("Course name is required.")
            return redirect(url_for("academic_centre"))

        if len(name) > 150 or len(course_code) > 50 or len(description) > 500:
            flash("One or more course fields exceed the allowed length.")
            return redirect(url_for("academic_centre"))

        course = AcademicCourse(
            user_id=current_user.id,
            name=name,
            course_code=course_code or None,
            description=description or None
        )

        db.session.add(course)
        db.session.commit()

        flash("Course created successfully!")
        return redirect(url_for("academic_centre"))

    courses = AcademicCourse.query.filter_by(
        user_id=current_user.id
    ).order_by(AcademicCourse.created_at.desc()).all()
    documents = AcademicDocument.query.filter_by(
    user_id=current_user.id
).order_by(AcademicDocument.uploaded_at.desc()).all()
    return render_template(
    "academic/index.html",
    courses=courses,
    documents=documents,
    user=current_user
)
# Academic document upload
@app.route("/academic/upload", methods=["POST"])
@login_required
def upload_academic_document():

    uploaded_file = request.files.get("document")
    course_id = request.form.get("course_id", type=int)

    if not uploaded_file or not uploaded_file.filename:
        flash("Please select a document to upload.")
        return redirect(url_for("academic_centre"))

    if not course_id:
        flash("Please select a course.")
        return redirect(url_for("academic_centre"))

    # Verify that the course belongs to the logged-in user.
    course = AcademicCourse.query.filter_by(
        id=course_id,
        user_id=current_user.id
    ).first()

    if course is None:
        flash("Selected course was not found.")
        return redirect(url_for("academic_centre"))

    original_filename = secure_filename(uploaded_file.filename)

    if not original_filename:
        flash("Invalid filename.")
        return redirect(url_for("academic_centre"))

    extension = Path(original_filename).suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        flash("Only PDF, DOCX and PPTX files are supported.")
        return redirect(url_for("academic_centre"))

    # Store files outside the public static directory.
    upload_directory = (
        Path(app.config["UPLOAD_FOLDER"])
        / str(current_user.id)
    )

    upload_directory.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid.uuid4().hex}{extension}"
    file_path = upload_directory / stored_filename

    try:
        uploaded_file.save(file_path)

        # Calculate SHA-256 hash of the uploaded file.
        digest = hashlib.sha256()

        with open(file_path, "rb") as uploaded:
            for chunk in iter(
                lambda: uploaded.read(1024 * 1024),
                b""
            ):
                digest.update(chunk)

        file_hash = digest.hexdigest()

        # Check whether identical content already exists
        # in this student's selected course.
        existing_document = AcademicDocument.query.filter_by(
            user_id=current_user.id,
            course_id=course.id,
            file_hash=file_hash
        ).first()

        if existing_document:
            file_path.unlink(missing_ok=True)

            flash(
                "This document has already been uploaded "
                "to this course."
            )
            return redirect(url_for("academic_centre"))

        # Extract readable text only after duplicate checking.
        extracted_text = extract_text(file_path)

        document = AcademicDocument(
            user_id=current_user.id,
            course_id=course.id,
            file_hash=file_hash,
            original_filename=original_filename,
            stored_filename=stored_filename,
            file_type=extension.lstrip("."),
            extracted_text=extracted_text,
            processing_status="processed"
        )

        db.session.add(document)
        db.session.commit()

    except DocumentProcessingError as exc:

        db.session.rollback()

        if file_path.exists():
            file_path.unlink()

        flash(str(exc))
        return redirect(url_for("academic_centre"))

    except IntegrityError:

        db.session.rollback()

        if file_path.exists():
            file_path.unlink()

        # A simultaneous upload may have inserted the same file.
        existing_document = AcademicDocument.query.filter_by(
            user_id=current_user.id,
            course_id=course.id,
            file_hash=file_hash
        ).first()

        if existing_document:
            flash(
                "This document has already been uploaded "
                "to this course."
            )
        else:
            app.logger.exception(
                "Academic document integrity error."
            )
            flash("The document could not be uploaded.")

        return redirect(url_for("academic_centre"))

    except Exception:

        db.session.rollback()

        if file_path.exists():
            file_path.unlink()

        app.logger.exception("Academic document upload failed.")

        flash("The document could not be uploaded.")
        return redirect(url_for("academic_centre"))

    # Automatically organize questions.
    try:
        result = process_document_questions(
            document.id,
            current_user.id
        )

        flash(
            f"Document uploaded successfully. "
            f"{result['questions_saved']} questions organized."
        )

    except Exception:

        db.session.rollback()

        app.logger.exception(
            "Question extraction failed for document %s",
            document.id
        )

        flash(
            "Document uploaded, but automatic question "
            "organization needs attention."
        )

    return redirect(url_for("academic_centre"))

# Ask CEIBA questions about an uploaded academic document.
@app.route(
    "/api/academic/documents/<int:document_id>/ask",
    methods=["POST"]
)
@login_required
def ask_academic_document(document_id):

    if not request.is_json:
        return jsonify({
            "error": "Request must contain JSON."
        }), 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request format."
        }), 400

    question = data.get("question", "")

    if not isinstance(question, str):
        return jsonify({
            "error": "Question must be text."
        }), 400

    question = question.strip()

    if not question:
        return jsonify({
            "error": "Please enter an academic question."
        }), 400

    if len(question) > 4000:
        return jsonify({
            "error": "Question exceeds the 4000-character limit."
        }), 400

    try:

        reply = answer_document_question(
            document_id=document_id,
            user_id=current_user.id,
            question=question,
            username=current_user.username
        )

        return jsonify({
            "document_id": document_id,
            "reply": reply
        }), 200

    except AcademicQuestionError as exc:

        error_message = str(exc)

        if "Document not found or access denied" in error_message:
            return jsonify({
                "error": "Document not found or access denied."
            }), 404

        if "cloud provider is not configured" in error_message:
            return jsonify({
                "error": error_message
            }), 503

        return jsonify({
            "error": error_message
        }), 400

    except CloudEngineError as exc:

        app.logger.warning(
            "Academic cloud answering unavailable: %s",
            exc
        )

        return jsonify({
            "error": "Academic AI answering is temporarily unavailable."
        }), 503

    except Exception:

        app.logger.exception(
            "Academic document question failed for document %s",
            document_id
        )

        return jsonify({
            "error": "Could not process the academic question."
        }), 500


@app.errorhandler(413)
def request_entity_too_large(error):
    flash("File is too large. Maximum allowed size is 16 MB.")
    return redirect(url_for("academic_centre"))
# CEIBA intelligent assistant workspace
@app.route("/assistant")
@login_required
def assistant():
    return render_template(
        "assistant.html",
        user=current_user
    )
# Create a new assistant conversation
@app.route("/api/assistant/conversations", methods=["POST"])
@login_required
def create_assistant_conversation():

    conversation = Conversation(
        user_id=current_user.id,
        title="New Conversation"
    )

    try:
        db.session.add(conversation)
        db.session.commit()

        return jsonify({
            "id": conversation.id,
            "title": conversation.title,
            "created_at": conversation.created_at.isoformat()
        }), 201

    except Exception:
        db.session.rollback()
        app.logger.exception("Failed to create assistant conversation.")

        return jsonify({
            "error": "Could not create conversation."
        }), 500


# List the logged-in user's conversations
@app.route("/api/assistant/conversations", methods=["GET"])
@login_required
def list_assistant_conversations():

    conversations = (
        Conversation.query
        .filter_by(user_id=current_user.id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )

    return jsonify({
        "conversations": [
            {
                "id": conversation.id,
                "title": conversation.title,
                "created_at": conversation.created_at.isoformat(),
                "updated_at": conversation.updated_at.isoformat()
            }
            for conversation in conversations
        ]
    }), 200
# Open an existing assistant conversation
@app.route("/api/assistant/conversations/<conversation_id>", methods=["GET"])
@login_required
def get_assistant_conversation(conversation_id):

    conversation = Conversation.query.filter_by(
        id=conversation_id,
        user_id=current_user.id
    ).first()

    if not conversation:
        return jsonify({
            "error": "Conversation not found."
        }), 404

    return jsonify({
        "id": conversation.id,
        "title": conversation.title,
        "messages": [
            {
                "id": message.id,
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at.isoformat()
            }
            for message in conversation.messages
        ]
    }), 200



# Generate a summary of an assistant conversation
@app.route("/api/assistant/conversations/<conversation_id>/summary", methods=["GET"])
@login_required
def summarize_assistant_conversation(conversation_id):

    from intelligence.context_engine import summarize_conversation

    conversation = Conversation.query.filter_by(
        id=conversation_id,
        user_id=current_user.id
    ).first()

    if not conversation:
        return jsonify({
            "error": "Conversation not found."
        }), 404

    history = [
        {
            "role": message.role,
            "content": message.content
        }
        for message in conversation.messages
        if message.role in ["user", "assistant"]
    ]

    summary = summarize_conversation(history)

    return jsonify({
        "conversation_id": conversation.id,
        "title": conversation.title,
        "message_count": len(history),
        "summary": summary
    }), 200


# Delete an assistant conversation
@app.route("/api/assistant/conversations/<conversation_id>", methods=["DELETE"])
@login_required
def delete_assistant_conversation(conversation_id):

    conversation = Conversation.query.filter_by(
        id=conversation_id,
        user_id=current_user.id
    ).first()

    if not conversation:
        return jsonify({
            "error": "Conversation not found."
        }), 404

    try:
        db.session.delete(conversation)
        db.session.commit()

        return jsonify({
            "message": "Conversation deleted successfully."
        }), 200

    except Exception:
        db.session.rollback()
        app.logger.exception("Failed to delete assistant conversation.")

        return jsonify({
            "error": "Could not delete conversation."
        }), 500
# CEIBA Assistant Chat API
@app.route("/api/assistant/chat", methods=["POST"])
@login_required
def assistant_chat():

    from intelligence.model_router import generate_response

    if not request.is_json:
        return jsonify({
            "error": "Request must contain JSON."
        }), 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request format."
        }), 400

    message = data.get("message", "")

    if not isinstance(message, str):
        return jsonify({
            "error": "Message must be text."
        }), 400

    message = message.strip()

    if not message:
        return jsonify({
            "error": "Please enter a message."
        }), 400

    if len(message) > 4000:
        return jsonify({
            "error": "Message is too long. Maximum length is 4000 characters."
        }), 400

    conversation_id = data.get("conversation_id")

    if not isinstance(conversation_id, str) or not conversation_id.strip():
        return jsonify({
            "error": "A valid conversation ID is required."
        }), 400

    conversation = Conversation.query.filter_by(
        id=conversation_id,
        user_id=current_user.id
    ).first()

    if not conversation:
        return jsonify({
            "error": "Conversation not found."
        }), 404

    try:
        # Retrieve recent conversation history.
        previous_messages = (
            ConversationMessage.query
            .filter_by(conversation_id=conversation.id)
            .order_by(ConversationMessage.created_at.desc())
            .limit(12)
            .all()
        )

        # Restore chronological order.
        previous_messages.reverse()

        history = [
            {
                "role": item.role,
                "content": item.content
            }
            for item in previous_messages
            if item.role in ["user", "assistant"]
        ]

        # Generate CEIBA's response.
        reply = generate_response(
            message,
            username=current_user.username,
            history=history
        )

        if not isinstance(reply, str):
            raise ValueError("Assistant returned an invalid response.")

        user_message = ConversationMessage(
            conversation_id=conversation.id,
            role="user",
            content=message
        )

        assistant_message = ConversationMessage(
            conversation_id=conversation.id,
            role="assistant",
            content=reply
        )

        if conversation.title == "New Conversation":
            conversation.title = message[:200]

        conversation.updated_at = datetime.now(timezone.utc)

        db.session.add(user_message)
        db.session.add(assistant_message)
        db.session.commit()

        return jsonify({
            "conversation_id": conversation.id,
            "reply": reply
        }), 200

    except Exception:
        db.session.rollback()

        app.logger.exception(
            "CEIBA assistant response or message persistence failed."
        )

        return jsonify({
            "error": "CEIBA encountered an internal error. Please try again."
        }), 500
# Logout
@app.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash("You have logged out.")

    return redirect(url_for("login"))



# Security-event ingestion API
@app.route("/api/events", methods=["POST"])
@login_required
def ingest_security_event():
    """Validate, analyze, and persist a submitted security event."""
    from flask import jsonify
    from event_processor import process_security_event

    if not request.is_json:
        return jsonify({
            "error": "Content-Type must be application/json."
        }), 400

    raw_event = request.get_json(silent=True)

    if not isinstance(raw_event, dict):
        return jsonify({
            "error": "Request body must be a JSON object."
        }), 400

    try:
        result = process_security_event(raw_event)

    except ValueError as exc:
        return jsonify({
            "error": str(exc)
        }), 400

    except Exception:
        app.logger.exception("Security-event processing failed.")
        return jsonify({
            "error": "The security event could not be processed."
        }), 500

    return jsonify({
        "message": "Security event processed successfully.",
        **result,
    }), 201


if __name__ == "__main__":
    app.run(debug=False)
