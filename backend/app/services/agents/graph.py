from langgraph.graph import END, START, StateGraph

from app.services.agents.nodes.agents import (
    investigation_node,
    log_analysis_node,
    report_generator_node,
    response_node,
    risk_assessment_node,
    threat_intel_node,
)
from app.services.agents.state import InvestigationState


def build_investigation_graph():
    """Compile the multi-agent LangGraph investigation workflow."""
    graph = StateGraph(InvestigationState)

    graph.add_node("log_analysis", log_analysis_node)
    graph.add_node("threat_intel", threat_intel_node)
    graph.add_node("investigation", investigation_node)
    graph.add_node("risk_assessment", risk_assessment_node)
    graph.add_node("response", response_node)
    graph.add_node("report_generator", report_generator_node)

    graph.add_edge(START, "log_analysis")
    graph.add_edge("log_analysis", "threat_intel")
    graph.add_edge("threat_intel", "investigation")
    graph.add_edge("investigation", "risk_assessment")
    graph.add_edge("risk_assessment", "response")
    graph.add_edge("response", "report_generator")
    graph.add_edge("report_generator", END)

    return graph.compile()


investigation_graph = build_investigation_graph()
