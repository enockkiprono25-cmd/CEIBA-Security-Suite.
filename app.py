from flask import Flask, render_template, request, redirect, url_for, flash
from config import Config
from extensions import db, login_manager
from models import User

from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)


app = Flask(__name__)

app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
login_manager.init_app(app)

login_manager.login_view = "login"


# Load logged-in user
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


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

            return redirect(url_for("dashboard"))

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


# Logout
@app.route("/logout")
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

# Create database tables
with app.app_context():
    db.create_all()


if __name__ == "__main__":  
    app.run(debug=True)
