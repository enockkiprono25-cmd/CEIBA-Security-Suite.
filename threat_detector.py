
"""
CEIBA SENTINEL — Threat Detection Engine v1.0

Analyzes structured security events using transparent rules.

This module does not perform network scanning, packet capture,
or actions against external systems.
"""

from collections import Counter
from ipaddress import ip_address


ALLOWED_SEVERITIES = {
    "info",
    "low",
    "medium",
    "high",
    "critical",
}

ALLOWED_EVENT_TYPES = {
    "login_success",
    "login_failure",
    "privilege_change",
    "security_alert",
    "system_event",
}


def validate_event(event):
    """Validate a structured event before analysis."""

    if not isinstance(event, dict):
        raise ValueError("Event must be a dictionary.")

    required_fields = {
        "source",
        "event_type",
        "severity",
        "message",
    }

    missing = required_fields - event.keys()

    if missing:
        raise ValueError(
            f"Missing required fields: {sorted(missing)}"
        )

    for field in required_fields:
        value = event[field]

        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"Field '{field}' must be a non-empty string."
            )

    if len(event["source"]) > 100:
        raise ValueError("Source exceeds 100 characters.")

    if len(event["message"]) > 2000:
        raise ValueError("Message exceeds 2000 characters.")

    event_type = event["event_type"].strip().lower()
    severity = event["severity"].strip().lower()

    if event_type not in ALLOWED_EVENT_TYPES:
        raise ValueError("Unsupported event type.")

    if severity not in ALLOWED_SEVERITIES:
        raise ValueError("Unsupported severity.")

    source_ip = event.get("source_ip")

    if source_ip is not None:
        if not isinstance(source_ip, str):
            raise ValueError("Source IP must be a string.")

        try:
            ip_address(source_ip)
        except ValueError as exc:
            raise ValueError(
                "Source IP must be a valid IPv4 or IPv6 address."
            ) from exc

    return {
        "source": event["source"].strip(),
        "event_type": event_type,
        "severity": severity,
        "message": event["message"].strip(),
        "source_ip": source_ip,
    }


def analyze_event(event):
    """
    Analyze one event.

    Returns a list of findings. An empty list means no rule
    matched; it does not prove that the event is harmless.
    """

    event = validate_event(event)
    findings = []

    if event["event_type"] == "privilege_change":
        findings.append({
            "rule_id": "CEIBA-PRIV-001",
            "title": "Privilege change requires review",
            "severity": "high",
            "explanation": (
                "A privilege-change event was recorded. "
                "Verify that the change was authorized."
            ),
        })

    if event["severity"] == "critical":
        findings.append({
            "rule_id": "CEIBA-SEV-001",
            "title": "Critical security event",
            "severity": "critical",
            "explanation": (
                "The submitted event is marked critical. "
                "Review the original event and its context."
            ),
        })

    message = event["message"].lower()

    if (
        event["event_type"] == "security_alert"
        and any(
            phrase in message
            for phrase in (
                "malware detected",
                "integrity violation",
                "unauthorized access",
            )
        )
    ):
        findings.append({
            "rule_id": "CEIBA-ALERT-001",
            "title": "Security alert requires investigation",
            "severity": "high",
            "explanation": (
                "The alert contains a recognized security indicator. "
                "Corroborate it with additional evidence."
            ),
        })

    return findings


def analyze_login_batch(events, threshold=5):
    """
    Identify source IP addresses with repeated login failures.

    `events` should be a collection of structured event records.
    `threshold` is the minimum number of failures to flag.

    This function analyzes supplied records only. It does not
    collect login activity from a live system.
    """

    if not isinstance(threshold, int) or isinstance(threshold, bool):
        raise ValueError("Threshold must be an integer.")

    if threshold < 2 or threshold > 1000:
        raise ValueError("Threshold must be between 2 and 1000.")

    failure_counts = Counter()

    for raw_event in events:
        event = validate_event(raw_event)

        if (
            event["event_type"] == "login_failure"
            and event["source_ip"] is not None
        ):
            failure_counts[event["source_ip"]] += 1

    findings = []

    for source_ip, count in sorted(failure_counts.items()):
        if count >= threshold:
            findings.append({
                "rule_id": "CEIBA-AUTH-001",
                "title": "Repeated login failures",
                "severity": "high",
                "source_ip": source_ip,
                "count": count,
                "explanation": (
                    f"{count} failed-login events were recorded "
                    f"for {source_ip}, meeting the configured "
                    f"threshold of {threshold}. Investigate the "
                    "source and relevant authentication logs."
                ),
            })

    return findings
