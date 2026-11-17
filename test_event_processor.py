import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from flask import Flask
from sqlalchemy import func

from extensions import db
from models import SecurityEvent, Incident
from event_processor import process_security_event
from threat_detector import validate_event


class CeibaEventProcessorTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.temp_dir = TemporaryDirectory()
        cls.db_path = Path(cls.temp_dir.name) / "ceiba_test.db"

        cls.test_app = Flask("ceiba_isolated_test_app")
        cls.test_app.config.update(
            TESTING=True,
            SECRET_KEY="test-only-key",
            SQLALCHEMY_DATABASE_URI=(
                "sqlite:///" + cls.db_path.as_posix()
            ),
            SQLALCHEMY_TRACK_MODIFICATIONS=False,
        )

        db.init_app(cls.test_app)

        with cls.test_app.app_context():
            db.create_all()

    @classmethod
    def tearDownClass(cls):
        with cls.test_app.app_context():
            db.session.remove()
            db.engine.dispose()

        cls.temp_dir.cleanup()

    def setUp(self):
        with self.test_app.app_context():
            db.session.remove()
            db.drop_all()
            db.create_all()

    def counts(self):
        return (
            db.session.query(
                func.count(SecurityEvent.id)
            ).scalar(),
            db.session.query(
                func.count(Incident.id)
            ).scalar(),
        )

    @staticmethod
    def valid_event():
        return {
            "source": "unit-test",
            "event_type": "system_event",
            "severity": "info",
            "message": "Routine synthetic test event.",
            "source_ip": "192.0.2.10",
        }

    def test_ordinary_event_creates_no_incident(self):
        with self.test_app.app_context():
            result = process_security_event({
                "source": "unit-test",
                "event_type": "system_event",
                "severity": "info",
                "message": "Routine system status update.",
            })

            self.assertEqual(result["findings_count"], 0)
            self.assertEqual(self.counts(), (1, 0))

    def test_privilege_change_creates_incident(self):
        with self.test_app.app_context():
            result = process_security_event({
                "source": "unit-test",
                "event_type": "privilege_change",
                "severity": "medium",
                "message": "Synthetic privilege change.",
            })

            self.assertGreaterEqual(result["findings_count"], 1)
            self.assertEqual(self.counts(), (1, 1))

    def test_critical_event_creates_incident(self):
        with self.test_app.app_context():
            result = process_security_event({
                "source": "unit-test",
                "event_type": "system_event",
                "severity": "critical",
                "message": "Synthetic critical event.",
            })

            self.assertEqual(result["findings_count"], 1)
            self.assertEqual(self.counts(), (1, 1))

    def test_security_alert_creates_incident(self):
        with self.test_app.app_context():
            result = process_security_event({
                "source": "unit-test",
                "event_type": "security_alert",
                "severity": "medium",
                "message": "Malware detected in a synthetic test.",
            })

            self.assertEqual(result["findings_count"], 1)
            self.assertEqual(self.counts(), (1, 1))

    def test_invalid_event_is_not_persisted(self):
        with self.test_app.app_context():
            with self.assertRaises(ValueError):
                process_security_event({
                    "source": "unit-test",
                    "event_type": "unknown_event",
                    "severity": "high",
                    "message": "Invalid event type.",
                })

            self.assertEqual(self.counts(), (0, 0))

    def test_missing_required_field_is_rejected(self):
        event = self.valid_event()
        del event["message"]

        with self.assertRaisesRegex(ValueError, "Missing required fields"):
            validate_event(event)

    def test_invalid_source_ip_is_rejected(self):
        event = self.valid_event()
        event["source_ip"] = "not-an-ip-address"

        with self.assertRaisesRegex(ValueError, "valid IPv4 or IPv6"):
            validate_event(event)

    def test_unsupported_severity_is_rejected(self):
        event = self.valid_event()
        event["severity"] = "emergency"

        with self.assertRaisesRegex(ValueError, "Unsupported severity"):
            validate_event(event)

    def test_empty_message_is_rejected(self):
        event = self.valid_event()
        event["message"] = "   "

        with self.assertRaisesRegex(ValueError, "non-empty string"):
            validate_event(event)

    def test_event_type_and_severity_are_normalized(self):
        event = self.valid_event()
        event["event_type"] = " SYSTEM_EVENT "
        event["severity"] = " INFO "

        normalized = validate_event(event)

        self.assertEqual(normalized["event_type"], "system_event")
        self.assertEqual(normalized["severity"], "info")

    def test_valid_ipv6_address_is_accepted(self):
        event = self.valid_event()
        event["source_ip"] = "2001:db8::1"

        normalized = validate_event(event)

        self.assertEqual(normalized["source_ip"], "2001:db8::1")


if __name__ == "__main__":
    unittest.main(verbosity=2)
