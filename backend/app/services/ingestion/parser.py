import csv
import io
import json
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from app.schemas.log import NormalizedSecurityEvent

ALLOWED_EXTENSIONS = {"csv", "json", "txt"}

IP_REGEX = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
USER_REGEX = re.compile(r"(?:user(?:name)?=|for (?:invalid user )?|usr[:=]\s*)([A-Za-z0-9._-]+)", re.IGNORECASE)
ISO_TS_REGEX = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?")
SYSLOG_TS_REGEX = re.compile(r"^([A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})")


def validate_log_file(filename: str, content_bytes: bytes, max_size_bytes: int) -> str:
    """Validate file extension, non-empty content, and size limit. Returns normalized extension."""
    if not filename or "." not in filename:
        raise ValueError("Filename must include a valid extension (.csv, .json, or .txt).")

    ext = filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file type '.{ext}'. Allowed types: csv, json, txt.")

    if not content_bytes or not content_bytes.strip():
        raise ValueError("Uploaded log file is empty.")

    if len(content_bytes) > max_size_bytes:
        raise ValueError(f"File exceeds maximum allowed size of {max_size_bytes // (1024 * 1024)} MB.")

    return ext


def _parse_timestamp(value: Any) -> Optional[datetime]:
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    text = str(value).strip()
    try:
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        return datetime.fromisoformat(text)
    except ValueError:
        pass

    for fmt in ("%Y-%m-%d %H:%M:%S", "%b %d %H:%M:%S", "%d/%b/%Y:%H:%M:%S %z", "%Y/%m/%d %H:%M:%S"):
        try:
            dt = datetime.strptime(text, fmt)
            if dt.year == 1900:
                dt = dt.replace(year=datetime.now(timezone.utc).year)
            return dt
        except ValueError:
            continue
    return None


def _infer_event_type(raw: Dict[str, Any], message: str = "") -> str:
    explicit = raw.get("event_type") or raw.get("event") or raw.get("action") or raw.get("type")
    if explicit:
        return str(explicit).strip().lower()

    lowered = message.lower()
    if any(k in lowered for k in ("failed password", "authentication failure", "invalid user", "login failed", "401")):
        return "auth_failure"
    if any(k in lowered for k in ("accepted password", "accepted publickey", "login success", "logged in")):
        return "auth_success"
    if any(k in lowered for k in ("sudo", "privilege", "su[", "root")):
        return "privilege_escalation"
    if any(k in lowered for k in ("port scan", "syn flood", "blocked", "denied", "drop")):
        return "network_alert"
    if any(k in lowered for k in ("powershell", "curl", "wget", "/bin/sh", "exec", "command")):
        return "process_execution"
    return "system_event"


def _infer_severity_hint(raw: Dict[str, Any], event_type: str) -> str:
    sev = raw.get("severity") or raw.get("level")
    if sev:
        return str(sev).strip().lower()
    if event_type in ("privilege_escalation", "network_alert", "process_execution"):
        return "high"
    if event_type == "auth_failure":
        return "medium"
    return "info"


def _normalize_dict(raw: Dict[str, Any]) -> NormalizedSecurityEvent:
    message = str(raw.get("message") or raw.get("msg") or raw.get("raw") or "")
    ts = _parse_timestamp(raw.get("timestamp") or raw.get("time") or raw.get("@timestamp") or raw.get("date"))
    if ts is None and message:
        iso_match = ISO_TS_REGEX.search(message)
        if iso_match:
            ts = _parse_timestamp(iso_match.group(0))

    source_ip = raw.get("source_ip") or raw.get("ip") or raw.get("src_ip") or raw.get("client_ip")
    if not source_ip and message:
        ip_match = IP_REGEX.search(message)
        if ip_match:
            source_ip = ip_match.group(0)

    username = raw.get("username") or raw.get("user") or raw.get("account")
    if not username and message:
        user_match = USER_REGEX.search(message)
        if user_match:
            username = user_match.group(1)

    event_type = _infer_event_type(raw, message)
    severity_hint = _infer_severity_hint(raw, event_type)

    return NormalizedSecurityEvent(
        timestamp=ts,
        source_ip=str(source_ip) if source_ip else None,
        username=str(username) if username else None,
        event_type=event_type,
        severity_hint=severity_hint,
        raw_data=raw,
    )


def parse_log_content(file_type: str, content_bytes: bytes) -> List[NormalizedSecurityEvent]:
    """Parse CSV, JSON (array, object, or JSONL), or TXT security logs into normalized events."""
    text = content_bytes.decode("utf-8", errors="replace")
    events: List[NormalizedSecurityEvent] = []

    if file_type == "csv":
        reader = csv.DictReader(io.StringIO(text))
        for row in reader:
            cleaned = {k.strip(): v for k, v in row.items() if k is not None}
            if cleaned:
                events.append(_normalize_dict(cleaned))

    elif file_type == "json":
        stripped = text.strip()
        try:
            parsed = json.loads(stripped)
            if isinstance(parsed, list):
                items = parsed
            elif isinstance(parsed, dict):
                items = parsed.get("events") or parsed.get("logs") or parsed.get("records") or [parsed]
            else:
                raise ValueError("JSON log must be an object or array of objects.")
            for item in items:
                if isinstance(item, dict):
                    events.append(_normalize_dict(item))
        except json.JSONDecodeError:
            # Fallback to JSON Lines (NDJSON)
            for line in stripped.splitlines():
                line = line.strip()
                if not line:
                    continue
                item = json.loads(line)
                if isinstance(item, dict):
                    events.append(_normalize_dict(item))

    elif file_type == "txt":
        for line_no, line in enumerate(text.splitlines(), start=1):
            stripped = line.strip()
            if not stripped:
                continue
            ts = None
            iso_match = ISO_TS_REGEX.search(stripped)
            if iso_match:
                ts = _parse_timestamp(iso_match.group(0))
            else:
                syslog_match = SYSLOG_TS_REGEX.match(stripped)
                if syslog_match:
                    ts = _parse_timestamp(syslog_match.group(1))

            ip_match = IP_REGEX.search(stripped)
            user_match = USER_REGEX.search(stripped)
            raw = {
                "line_number": line_no,
                "message": stripped,
                "timestamp": ts.isoformat() if ts else None,
                "source_ip": ip_match.group(0) if ip_match else None,
                "username": user_match.group(1) if user_match else None,
            }
            events.append(_normalize_dict(raw))

    if not events:
        raise ValueError("No parseable security events found in the uploaded file.")

    return events
