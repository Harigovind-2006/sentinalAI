from collections import defaultdict
from typing import Dict, List

from app.schemas.log import DetectionFinding, NormalizedSecurityEvent

SUSPICIOUS_CMD_KEYWORDS = (
    "powershell",
    "encodedcommand",
    "wget ",
    "curl ",
    "nc ",
    "/bin/sh",
    "/bin/bash",
    "sql_injection",
    "union select",
    "<script>",
    "mimikatz",
    "chmod +x",
)


def _mark_events(
    events: List[NormalizedSecurityEvent],
    indices: List[int],
    rule_id: str,
) -> None:
    for idx in indices:
        events[idx].is_suspicious = True
        if events[idx].detection_rule:
            if rule_id not in events[idx].detection_rule:
                events[idx].detection_rule = f"{events[idx].detection_rule},{rule_id}"
        else:
            events[idx].detection_rule = rule_id


def run_detection_rules(events: List[NormalizedSecurityEvent]) -> List[DetectionFinding]:
    """Run deterministic security detection rules on normalized events."""
    findings: List[DetectionFinding] = []

    failed_by_ip: Dict[str, List[int]] = defaultdict(list)
    failed_by_user: Dict[str, List[int]] = defaultdict(list)
    success_by_user: Dict[str, List[int]] = defaultdict(list)
    events_by_ip: Dict[str, List[int]] = defaultdict(list)
    priv_indices: List[int] = []
    cmd_indices: List[int] = []

    for idx, ev in enumerate(events):
        if ev.source_ip:
            events_by_ip[ev.source_ip].append(idx)

        etype = ev.event_type.lower()
        if "fail" in etype or "invalid" in etype or "401" in etype:
            if ev.source_ip:
                failed_by_ip[ev.source_ip].append(idx)
            if ev.username:
                failed_by_user[ev.username].append(idx)
        elif "success" in etype or "login_ok" in etype:
            if ev.username:
                success_by_user[ev.username].append(idx)

        if "privilege" in etype or "sudo" in etype or ev.username == "root":
            priv_indices.append(idx)

        raw_blob = str(ev.raw_data).lower()
        if any(kw in raw_blob for kw in SUSPICIOUS_CMD_KEYWORDS):
            cmd_indices.append(idx)

    # Rule 1: Brute-force failed logins from a single IP
    for ip, indices in failed_by_ip.items():
        if len(indices) >= 5:
            _mark_events(events, indices, "RULE-AUTH-001")
            users = sorted({events[i].username for i in indices if events[i].username})
            findings.append(
                DetectionFinding(
                    rule_id="RULE-AUTH-001",
                    rule_name="Repeated Failed Authentication Attempts (Possible Brute Force)",
                    severity="high" if len(indices) >= 10 else "medium",
                    confidence=0.85,
                    description=f"Detected {len(indices)} failed authentication attempts from IP {ip}.",
                    matched_event_indices=indices,
                    source_ips=[ip],
                    usernames=users,
                )
            )

    # Rule 2: Failed logins followed by successful login for the same user
    for user, fail_indices in failed_by_user.items():
        succ_indices = success_by_user.get(user, [])
        if len(fail_indices) >= 3 and succ_indices:
            last_fail = max(fail_indices)
            later_successes = [i for i in succ_indices if i > last_fail or len(succ_indices) > 0]
            if later_successes:
                combined = sorted(set(fail_indices + later_successes))
                _mark_events(events, combined, "RULE-AUTH-002")
                ips = sorted({events[i].source_ip for i in combined if events[i].source_ip})
                findings.append(
                    DetectionFinding(
                        rule_id="RULE-AUTH-002",
                        rule_name="Multiple Failed Logins Followed by Successful Login",
                        severity="high",
                        confidence=0.82,
                        description=(
                            f"User '{user}' experienced {len(fail_indices)} failed login attempts "
                            f"followed by {len(later_successes)} successful login(s). Potential credential compromise."
                        ),
                        matched_event_indices=combined,
                        source_ips=ips,
                        usernames=[user],
                    )
                )

    # Rule 3: Privilege escalation or root activity
    if priv_indices:
        _mark_events(events, priv_indices, "RULE-PRIV-001")
        ips = sorted({events[i].source_ip for i in priv_indices if events[i].source_ip})
        users = sorted({events[i].username for i in priv_indices if events[i].username})
        findings.append(
            DetectionFinding(
                rule_id="RULE-PRIV-001",
                rule_name="Privileged Account or Elevation Activity",
                severity="medium",
                confidence=0.70,
                description=f"Observed {len(priv_indices)} privileged or root-level event(s) requiring review.",
                matched_event_indices=priv_indices,
                source_ips=ips,
                usernames=users,
            )
        )

    # Rule 4: High-frequency network/request burst from a single IP
    for ip, indices in events_by_ip.items():
        if len(indices) >= 15 and ip not in failed_by_ip:
            _mark_events(events, indices, "RULE-NET-001")
            findings.append(
                DetectionFinding(
                    rule_id="RULE-NET-001",
                    rule_name="High-Frequency Activity Burst from Single IP",
                    severity="medium",
                    confidence=0.68,
                    description=f"IP {ip} generated {len(indices)} events in the uploaded log window.",
                    matched_event_indices=indices,
                    source_ips=[ip],
                    usernames=[],
                )
            )

    # Rule 5: Suspicious command or payload indicators
    if cmd_indices:
        _mark_events(events, cmd_indices, "RULE-EXEC-001")
        ips = sorted({events[i].source_ip for i in cmd_indices if events[i].source_ip})
        users = sorted({events[i].username for i in cmd_indices if events[i].username})
        findings.append(
            DetectionFinding(
                rule_id="RULE-EXEC-001",
                rule_name="Suspicious Command or Exploit Pattern Detected",
                severity="critical",
                confidence=0.88,
                description=f"Detected {len(cmd_indices)} event(s) containing suspicious command or payload signatures.",
                matched_event_indices=cmd_indices,
                source_ips=ips,
                usernames=users,
            )
        )

    return findings
