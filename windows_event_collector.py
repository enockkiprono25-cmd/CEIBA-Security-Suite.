"""CEIBA Security Suite: read-only Windows Security event collector.

This module reads Windows Security events and normalizes selected
event IDs into CEIBA-compatible event dictionaries.

It does not modify Windows audit settings or persist events to CEIBA.
"""

from datetime import datetime, timezone
import xml.etree.ElementTree as ET


WINDOWS_EVENT_TYPES = {
    4624: "login_success",
    4625: "login_failure",
    4672: "privilege_change",
    4720: "security_alert",
    4798: "system_event",
    5379: "system_event",
}

SUPPORTED_EVENT_IDS = set(WINDOWS_EVENT_TYPES)


def normalize_windows_event(
    event_id,
    record_id,
    timestamp,
    computer,
    event_xml,
):
    """Convert a Windows event into a CEIBA-compatible dictionary."""

    if event_id not in SUPPORTED_EVENT_IDS:
        raise ValueError(f"Unsupported Windows event ID: {event_id}")

    if not isinstance(event_xml, str) or not event_xml.strip():
        raise ValueError("Event XML must be a non-empty string.")

    try:
        root = ET.fromstring(event_xml)
    except ET.ParseError as exc:
        raise ValueError("Invalid Windows event XML.") from exc

    fields = {}

    for element in root.findall("./{*}EventData/{*}Data"):
        name = element.attrib.get("Name")

        if name:
            fields[name] = element.text or ""

    # Include useful context while keeping the message within the
    # existing SecurityEvent.message column limit.
    details = [
        f"Windows Event ID: {event_id}",
        f"Record ID: {record_id}",
        f"Computer: {computer}",
    ]

    for key in (
        "TargetUserName",
        "SubjectUserName",
        "TargetDomainName",
        "CallerProcessName",
        "ProcessName",
        "IpAddress",
        "LogonType",
    ):
        value = fields.get(key)

        if value:
            details.append(f"{key}: {value}")

    message = "; ".join(details)[:2000]

    # Windows event timestamps are expected to be timezone-aware.
    if isinstance(timestamp, datetime):
        occurred_at = timestamp
        if occurred_at.tzinfo is None:
            occurred_at = occurred_at.replace(tzinfo=timezone.utc)
        occurred_at = occurred_at.astimezone(timezone.utc).isoformat()
    else:
        occurred_at = str(timestamp)

    return {
        "source": "windows_security",
        "event_type": WINDOWS_EVENT_TYPES[event_id],
        "severity": "info",
        "message": message,
        "source_ip": None,
        "occurred_at": occurred_at,
        "windows_event_id": int(event_id),
        "windows_record_id": int(record_id),
        "computer": str(computer),
        "fields": fields,
    }


def collect_windows_events(limit=20, event_ids=None):
    """Read a bounded set of Windows Security events.

    Requires a Windows environment and sufficient permissions.
    Does not change system configuration or write to the CEIBA DB.
    """

    if not isinstance(limit, int) or isinstance(limit, bool):
        raise ValueError("Limit must be an integer.")

    if not 1 <= limit <= 500:
        raise ValueError("Limit must be between 1 and 500.")

    selected_ids = (
        SUPPORTED_EVENT_IDS
        if event_ids is None
        else set(event_ids)
    )

    invalid_ids = selected_ids - SUPPORTED_EVENT_IDS
    if invalid_ids:
        raise ValueError(
            f"Unsupported event IDs requested: {sorted(invalid_ids)}"
        )

    try:
        import win32evtlog
    except ImportError as exc:
        raise RuntimeError(
            "Windows event reading support is unavailable. "
            "Install the pywin32 package in the collector's "
            "Python environment."
        ) from exc

    handle = None
    results = []

    try:
        handle = win32evtlog.OpenEventLog(None, "Security")

        flags = (
            win32evtlog.EVENTLOG_BACKWARDS_READ
            | win32evtlog.EVENTLOG_SEQUENTIAL_READ
        )

        # Scan a bounded number of records so a busy log cannot
        # cause an unbounded collection operation.
        scanned = 0
        scan_limit = max(limit * 20, 100)

        while len(results) < limit and scanned < scan_limit:
            batch = win32evtlog.ReadEventLog(handle, flags, 0)

            if not batch:
                break

            for record in batch:
                scanned += 1

                if record.EventID not in selected_ids:
                    if scanned >= scan_limit:
                        break
                    continue

                event_time = record.TimeGenerated.replace(
                    tzinfo=timezone.utc
                )

                # Event details will be added in the next integration
                # step using structured XML from the Windows API.
                normalized = normalize_windows_event(
                    event_id=record.EventID,
                    record_id=record.RecordNumber,
                    timestamp=event_time,
                    computer=record.ComputerName or "unknown",
                    event_xml=(
                        "<Event><EventData></EventData></Event>"
                    ),
                )

                results.append(normalized)

                if len(results) >= limit or scanned >= scan_limit:
                    break

        return results

    except Exception as exc:
        raise RuntimeError(
            "Could not read the Windows Security log. "
            "Check Windows permissions and the collector environment."
        ) from exc

    finally:
        if handle is not None:
            win32evtlog.CloseEventLog(handle)
