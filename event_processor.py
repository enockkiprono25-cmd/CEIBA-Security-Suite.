"""CEIBA Security Suite: security-event processing and persistence."""

from threat_detector import analyze_event, validate_event
from models import SecurityEvent, Incident
from extensions import db


def process_security_event(raw_event):
    """
    Validate, analyze, and persist one security event.

    Returns a dictionary containing the saved event and its findings.

    All database writes are committed together. If persistence fails,
    the transaction is rolled back.
    """

    # Validate before opening a database transaction.
    event = validate_event(raw_event)

    # Analyze the normalized event using existing detection rules.
    findings = analyze_event(event)

    try:
        security_event = SecurityEvent(
            source=event["source"],
            event_type=event["event_type"],
            severity=event["severity"],
            message=event["message"],
            source_ip=event.get("source_ip"),
        )

        db.session.add(security_event)

        # Obtain the generated event ID before creating incidents.
        db.session.flush()

        incidents = []

        for finding in findings:
            incident = Incident(
                event_id=security_event.id,
                title=finding["title"],
                severity=finding["severity"],
                explanation=finding["explanation"],
                status="open",
            )

            db.session.add(incident)
            incidents.append(incident)

        db.session.commit()

        return {
            "event_id": security_event.id,
            "event_type": security_event.event_type,
            "findings_count": len(findings),
            "incident_ids": [incident.id for incident in incidents],
            "findings": findings,
        }

    except Exception:
        db.session.rollback()
        raise
