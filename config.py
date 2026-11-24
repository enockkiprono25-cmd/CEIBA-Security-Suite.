import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("CEIBA_SECRET_KEY")

    if not SECRET_KEY:
        raise RuntimeError(
            "CEIBA_SECRET_KEY environment variable is not configured."
        )

    DATABASE_URL = os.environ.get("DATABASE_URL")

    if DATABASE_URL:
        if DATABASE_URL.startswith("postgres://"):
            DATABASE_URL = DATABASE_URL.replace(
                "postgres://",
                "postgresql+psycopg://",
                1
            )
        elif DATABASE_URL.startswith("postgresql://"):
            DATABASE_URL = DATABASE_URL.replace(
                "postgresql://",
                "postgresql+psycopg://",
                1
            )

        SQLALCHEMY_DATABASE_URI = DATABASE_URL
    else:
        SQLALCHEMY_DATABASE_URI = (
            "sqlite:///" + os.path.join(
                BASE_DIR, "instance", "database.db"
            )
        )

    UPLOAD_FOLDER = os.environ.get(
        "CEIBA_UPLOAD_FOLDER",
        os.path.join(BASE_DIR, "instance", "uploads")
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_SECURE = (
        os.environ.get("CEIBA_SESSION_COOKIE_SECURE", "").lower()
        in {"1", "true", "yes"}
    )

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
