import json
from typing import Any, Dict, List, Optional

from app.core.config import get_settings
from app.services.agents.state import InvestigationState
from app.services.rag.pipeline import rag_pipeline


def _invoke_gemini_json(system_prompt: str, user_prompt: str) -> Optional[Dict[str, Any]]:
    """Call Gemini via LangChain and parse JSON output; return None if unconfigured or on failure."""
    settings = get_settings()
    if not settings.gemini_api_key:
        return None

    try:
        from langchain_core.messages import HumanMessage, SystemMessage
        from langchain_google_genai import ChatGoogleGenerativeAI

        llm = ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            google_api_key=settings.gemini_api_key,
            temperature=0.2,
        )
        response = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)])
        content = str(response.content).strip()
        if content.startswith("```"):
            content = content.strip("`")
            if content.startswith("json"):
                content = content[4:].strip()
        return json.loads(content)
    except Exception:
        return None


def _record_agent_step(
    state: InvestigationState,
    agent_name: str,
    output: Dict[str, Any],
    status: str = "completed",
) -> List[Dict[str, Any]]:
    logs = list(state.get("agent_logs", []))
    logs.append({"agent_name": agent_name, "status": status, "output": output})
    return logs


def log_analysis_node(state: InvestigationState) -> InvestigationState:
    """Structure suspicious events, IPs, usernames, and rule triggers."""
    events = state.get("suspicious_events", [])
    ips = sorted({ev.get("source_ip") for ev in events if ev.get("source_ip")})
    users = sorted({ev.get("username") for ev in events if ev.get("username")})
    rules = sorted({ev.get("detection_rule") for ev in events if ev.get("detection_rule")})
    event_types = sorted({ev.get("event_type", "unknown") for ev in events})

    analysis = {
        "suspicious_event_count": len(events),
        "unique_source_ips": ips,
        "affected_usernames": users,
        "triggered_rules": rules,
        "event_types": event_types,
    }
    return {
        "log_analysis": analysis,
        "agent_logs": _record_agent_step(state, "Log Analysis Agent", analysis),
    }


def threat_intel_node(state: InvestigationState) -> InvestigationState:
    """Retrieve relevant cybersecurity guidance and MITRE/NIST context via RAG."""
    analysis = state.get("log_analysis", {})
    query_parts = [
        state.get("incident_title", ""),
        state.get("incident_description", ""),
        " ".join(analysis.get("event_types", [])),
        " ".join(analysis.get("triggered_rules", [])),
    ]
    query_text = " ".join(p for p in query_parts if p).strip() or "authentication brute force incident response"

    try:
        chunks = rag_pipeline.query(query_text=query_text, top_k=5)
        intel = [chunk.model_dump() for chunk in chunks]
    except Exception:
        intel = []

    return {
        "threat_intel": intel,
        "agent_logs": _record_agent_step(
            state,
            "Threat Intelligence Agent",
            {"query": query_text, "retrieved_count": len(intel), "citations": intel},
        ),
    }


def investigation_node(state: InvestigationState) -> InvestigationState:
    """Correlate suspicious events with retrieved threat intelligence."""
    analysis = state.get("log_analysis", {})
    intel = state.get("threat_intel", [])
    events_preview = state.get("suspicious_events", [])[:15]

    system_prompt = (
        "You are a senior cybersecurity Investigation Agent. "
        "Correlate the suspicious log events with the retrieved threat intelligence. "
        "Frame conclusions carefully as a POTENTIAL incident—never claim certainty without direct proof. "
        "Return valid JSON with keys: summary, attack_hypothesis, supporting_evidence (list of strings), "
        "uncertainties (list of strings), citations (list of strings)."
    )
    user_prompt = json.dumps(
        {
            "incident_title": state.get("incident_title"),
            "incident_description": state.get("incident_description"),
            "log_analysis": analysis,
            "sample_events": events_preview,
            "threat_intel": intel,
        },
        default=str,
    )

    llm_result = _invoke_gemini_json(system_prompt, user_prompt)
    if llm_result is None:
        citations = [f"{item.get('source', 'KB')}: {item.get('title', 'Reference')}" for item in intel]
        llm_result = {
            "summary": (
                f"Potential security incident involving {analysis.get('suspicious_event_count', 0)} "
                f"suspicious event(s) across rules {analysis.get('triggered_rules', [])}."
            ),
            "attack_hypothesis": "Observed event sequence is consistent with automated probing or credential access attempts.",
            "supporting_evidence": [
                f"Triggered rules: {', '.join(analysis.get('triggered_rules', [])) or 'N/A'}",
                f"Source IPs involved: {', '.join(analysis.get('unique_source_ips', [])) or 'N/A'}",
                f"Usernames involved: {', '.join(analysis.get('affected_usernames', [])) or 'N/A'}",
            ],
            "uncertainties": [
                "Automated analysis relies on uploaded log scope; host/endpoint telemetry was not provided.",
            ],
            "citations": citations,
        }

    return {
        "investigation_findings": llm_result,
        "agent_logs": _record_agent_step(state, "Investigation Agent", llm_result),
    }


def risk_assessment_node(state: InvestigationState) -> InvestigationState:
    """Estimate incident severity, impact, and confidence score."""
    analysis = state.get("log_analysis", {})
    findings = state.get("investigation_findings", {})

    system_prompt = (
        "You are a cybersecurity Risk Assessment Agent. "
        "Assess the incident severity (low, medium, high, critical), confidence (0.0 to 1.0), "
        "and potential business/system impact. Return valid JSON with keys: severity, confidence, impact, rationale."
    )
    user_prompt = json.dumps({"log_analysis": analysis, "investigation_findings": findings}, default=str)

    llm_result = _invoke_gemini_json(system_prompt, user_prompt)
    if llm_result is None:
        count = analysis.get("suspicious_event_count", 0)
        rules = analysis.get("triggered_rules", [])
        if any("EXEC" in r for r in rules):
            severity, confidence = "critical", 0.88
        elif any("AUTH-002" in r for r in rules) or count >= 10:
            severity, confidence = "high", 0.82
        elif count >= 3:
            severity, confidence = "medium", 0.72
        else:
            severity, confidence = "low", 0.60

        llm_result = {
            "severity": severity,
            "confidence": confidence,
            "impact": "Potential unauthorized access or service disruption if activity is malicious.",
            "rationale": f"Based on {count} suspicious event(s) and triggered rules: {rules}.",
        }

    return {
        "risk_assessment": llm_result,
        "agent_logs": _record_agent_step(state, "Risk Assessment Agent", llm_result),
    }


def response_node(state: InvestigationState) -> InvestigationState:
    """Propose prioritized defensive recommendations for analyst review."""
    findings = state.get("investigation_findings", {})
    risk = state.get("risk_assessment", {})

    system_prompt = (
        "You are a cybersecurity Response Agent. "
        "Propose prioritized defensive recommendations for human analyst review (never autonomous blocking). "
        "Return valid JSON with key 'recommendations' containing a list of objects with keys: "
        "priority (P1/P2/P3), action, rationale."
    )
    user_prompt = json.dumps({"findings": findings, "risk_assessment": risk}, default=str)

    llm_result = _invoke_gemini_json(system_prompt, user_prompt)
    if llm_result and isinstance(llm_result.get("recommendations"), list):
        recommendations = llm_result["recommendations"]
    else:
        recommendations = [
            {
                "priority": "P1",
                "action": "Verify affected user accounts and force password/token rotation if unauthorized access is confirmed.",
                "rationale": "Mitigates potential credential compromise.",
            },
            {
                "priority": "P2",
                "action": "Review firewall/WAF logs for the flagged source IP addresses and consider temporary rate-limiting.",
                "rationale": "Reduces ongoing brute-force or scanning exposure.",
            },
            {
                "priority": "P3",
                "action": "Correlate with endpoint and identity provider logs before closing the incident.",
                "rationale": "Confirms scope and rules out benign administrative activity.",
            },
        ]

    return {
        "response_recommendations": recommendations,
        "agent_logs": _record_agent_step(
            state,
            "Response Agent",
            {"recommendations": recommendations},
        ),
    }


def report_generator_node(state: InvestigationState) -> InvestigationState:
    """Assemble the final structured investigation report."""
    risk = state.get("risk_assessment", {})
    findings = state.get("investigation_findings", {})
    report = {
        "incident_id": state.get("incident_id"),
        "title": state.get("incident_title"),
        "severity": risk.get("severity", "medium"),
        "confidence": risk.get("confidence", 0.5),
        "executive_summary": findings.get("summary", ""),
        "attack_hypothesis": findings.get("attack_hypothesis", ""),
        "log_analysis": state.get("log_analysis", {}),
        "supporting_evidence": findings.get("supporting_evidence", []),
        "uncertainties": findings.get("uncertainties", []),
        "threat_intel_citations": state.get("threat_intel", []),
        "recommended_actions": state.get("response_recommendations", []),
    }
    return {
        "final_report": report,
        "agent_logs": _record_agent_step(state, "Report Generator Agent", report),
    }
