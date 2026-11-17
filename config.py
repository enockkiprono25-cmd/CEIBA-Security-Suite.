
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("CEIBA_SECRET_KEY")

    if not SECRET_KEY:
        raise RuntimeError(
            "CEIBA_SECRET_KEY environment variable is not configured."
        )

    SQLALCHEMY_DATABASE_URI = (
        "sqlite:///" + os.path.join(BASE_DIR, "instance", "database.db")
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
