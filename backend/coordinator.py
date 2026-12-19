
from datetime import datetime, timezone
from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

from agents.log_analysis_agent import analyze_logs
from agents.database_agent import investigate_database
from agents.infrastructure_agent import investigate_infrastructure
from agents.deployment_agent import investigate_deployment
from agents.dependency_agent import investigate_dependencies


# --------------------------------------------------
# 1. Define the shared investigation state
# --------------------------------------------------

class InvestigationState(TypedDict, total=False):
    incident_id: str
    log_analysis: Any
    database_findings: Any
    infrastructure_findings: Any
    deployment_findings: Any
    dependency_findings: Any
    agent_errors: list
    investigation_status: str
    investigation_time: str


# --------------------------------------------------
# 2. Define individual agent nodes
# --------------------------------------------------

def log_analysis_node(state: InvestigationState):
    try:
        result = analyze_logs()
        return {"log_analysis": result}
    except Exception as error:
        return {
            "log_analysis": None,
            "agent_errors": [
                f"Log Analysis Agent: {str(error)}"
            ]
        }


def database_node(state: InvestigationState):
    try:
        result = investigate_database()
        return {"database_findings": result}
    except Exception as error:
        return {
            "database_findings": None,
            "agent_errors": [
                f"Database Agent: {str(error)}"
            ]
        }


def infrastructure_node(state: InvestigationState):
    try:
        result = investigate_infrastructure()
        return {"infrastructure_findings": result}
    except Exception as error:
        return {
            "infrastructure_findings": None,
            "agent_errors": [
                f"Infrastructure Agent: {str(error)}"
            ]
        }


def deployment_node(state: InvestigationState):
    try:
        result = investigate_deployment()
        return {"deployment_findings": result}
    except Exception as error:
        return {
            "deployment_findings": None,
            "agent_errors": [
                f"Deployment Agent: {str(error)}"
            ]
        }


def dependency_node(state: InvestigationState):
    try:
        result = investigate_dependencies()
        return {"dependency_findings": result}
    except Exception as error:
        return {
            "dependency_findings": None,
            "agent_errors": [
                f"Dependency Agent: {str(error)}"
            ]
        }


# --------------------------------------------------
# 3. Build the LangGraph workflow
# --------------------------------------------------

workflow = StateGraph(InvestigationState)

workflow.add_node("log_analysis", log_analysis_node)
workflow.add_node("database", database_node)
workflow.add_node("infrastructure", infrastructure_node)
workflow.add_node("deployment", deployment_node)
workflow.add_node("dependency", dependency_node)

# Execute the agents in sequence
workflow.add_edge(START, "log_analysis")
workflow.add_edge("log_analysis", "database")
workflow.add_edge("database", "infrastructure")
workflow.add_edge("infrastructure", "deployment")
workflow.add_edge("deployment", "dependency")
workflow.add_edge("dependency", END)

# Compile the graph
investigation_graph = workflow.compile()


# --------------------------------------------------
# 4. Main function to run the investigation
# --------------------------------------------------

def run_full_investigation():

    initial_state = {
        "incident_id": "INC-001",
        "agent_errors": [],
        "investigation_status": "STARTED"
    }

    result = investigation_graph.invoke(initial_state)

    result["investigation_status"] = (
        "COMPLETED WITH ERRORS"
        if result.get("agent_errors")
        else "COMPLETED"
    )

    result["investigation_time"] = datetime.now(
        timezone.utc
    ).isoformat()

    return result
