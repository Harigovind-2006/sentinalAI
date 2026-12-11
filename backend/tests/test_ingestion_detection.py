import pytest

from app.services.detection.engine import run_detection_rules
from app.services.ingestion.parser import parse_log_content, validate_log_file


def test_validate_log_file_rejects_invalid_extension():
    with pytest.raises(ValueError, match="Unsupported file type"):
        validate_log_file("malware.exe", b"data", 1024 * 1024)


def test_parse_json_and_detect_bruteforce_with_success():
    raw_json = b"""[
      {"timestamp": "2026-12-10T08:00:01Z", "source_ip": "10.0.0.5", "username": "jdoe", "event_type": "auth_failure"},
      {"timestamp": "2026-12-10T08:00:02Z", "source_ip": "10.0.0.5", "username": "jdoe", "event_type": "auth_failure"},
      {"timestamp": "2026-12-10T08:00:03Z", "source_ip": "10.0.0.5", "username": "jdoe", "event_type": "auth_failure"},
      {"timestamp": "2026-12-10T08:00:04Z", "source_ip": "10.0.0.5", "username": "jdoe", "event_type": "auth_failure"},
      {"timestamp": "2026-12-10T08:00:05Z", "source_ip": "10.0.0.5", "username": "jdoe", "event_type": "auth_failure"},
      {"timestamp": "2026-12-10T08:00:10Z", "source_ip": "10.0.0.5", "username": "jdoe", "event_type": "auth_success"}
    ]"""
    events = parse_log_content("json", raw_json)
    assert len(events) == 6

    findings = run_detection_rules(events)
    rule_ids = {f.rule_id for f in findings}
    assert "RULE-AUTH-001" in rule_ids
    assert "RULE-AUTH-002" in rule_ids
    assert all(ev.is_suspicious for ev in events)


def test_parse_txt_syslog_and_detect_suspicious_command():
    raw_txt = (
        b"2026-12-10T09:15:00Z Failed password for invalid user root from 192.168.1.50\n"
        b"2026-12-10T09:16:00Z user=alice executed powershell -EncodedCommand ZQBjAGgAbwA=\n"
    )
    events = parse_log_content("txt", raw_txt)
    assert len(events) == 2
    assert events[0].source_ip == "192.168.1.50"

    findings = run_detection_rules(events)
    rule_ids = {f.rule_id for f in findings}
    assert "RULE-EXEC-001" in rule_ids
