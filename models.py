from datetime import datetime, timezone

from flask_login import UserMixin

from extensions import db


def utc_now():
    """Return the current UTC time."""
    return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(100),
        unique=True,
        nullable=False,
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False,
    )

    password = db.Column(
        db.String(255),
        nullable=False,
    )

    def __repr__(self):
        return f"<User {self.username}>"


class SecurityEvent(db.Model):
    """A validated security event submitted for analysis."""

    __tablename__ = "security_events"

    id = db.Column(db.Integer, primary_key=True)

    source = db.Column(
        db.String(100),
        nullable=False,
    )

    event_type = db.Column(
        db.String(80),
        nullable=False,
        index=True,
    )

    severity = db.Column(
        db.String(20),
        nullable=False,
        default="info",
    )

    message = db.Column(
        db.String(2000),
        nullable=False,
    )

    source_ip = db.Column(
        db.String(45),
        nullable=True,
    )

    occurred_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )

    incidents = db.relationship(
        "Incident",
        back_populates="event",
        lazy=True,
    )

    def __repr__(self):
        return (
            f"<SecurityEvent id={self.id} "
            f"type={self.event_type!r}>"
        )


class Incident(db.Model):
    """A finding requiring review by a security analyst."""

    __tablename__ = "incidents"

    id = db.Column(db.Integer, primary_key=True)

    event_id = db.Column(
        db.Integer,
        db.ForeignKey("security_events.id"),
        nullable=False,
        index=True,
    )

    title = db.Column(
        db.String(200),
        nullable=False,
    )

    severity = db.Column(
        db.String(20),
        nullable=False,
        default="medium",
    )

    explanation = db.Column(
        db.String(2000),
        nullable=False,
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="open",
        index=True,
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )

    event = db.relationship(
        "SecurityEvent",
        back_populates="incidents",
    )

    def __repr__(self):
        return (
            f"<Incident id={self.id} "
            f"severity={self.severity!r} "
            f"status={self.status!r}>"
        )