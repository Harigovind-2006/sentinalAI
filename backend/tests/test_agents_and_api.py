from fastapi.testclient import TestClient

from app.services.agents.graph import investigation_graph
from app.services.reports.pdf_export import generate_report_pdf
from main import app


def test_health_endpoint():
    client = TestClient(app)
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_investigation_graph_offline_fallback(monkeypatch):
    # Ensure RAG query doesn't require an initialized ChromaDB or model download during unit tests
    monkeypatch.setattr("app.services.agents.nodes.agents.rag_pipeline.query", lambda **kwargs: [])

    result = investigation_graph.invoke(
        {
            "investigation_id": "inv-1",
            "incident_id": "inc-1",
            "project_id": "proj-1",
            "incident_title": "Repeated Failed Authentication Attempts",
            "incident_description": "5 failed logins followed by success",
            "suspicious_events": [
                {
                    "source_ip": "185.220.101.4",
                    "username": "admin",
                    "event_type": "auth_failure",
                    "detection_rule": "RULE-AUTH-002",
                }
            ],
            "agent_logs": [],
        }
    )

    assert len(result["agent_logs"]) == 6
    assert result["final_report"]["severity"] == "high"
    assert result["final_report"]["recommended_actions"]

    pdf_bytes = generate_report_pdf(result["final_report"])
    assert pdf_bytes.startswith(b"%PDF")
