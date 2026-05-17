from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.nodes import planner_node, executor_node, lead_extractor_node, validator_node, update_memory_node

def build_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("planner", planner_node)
    workflow.add_node("lead_extractor", lead_extractor_node)
    workflow.add_node("executor", executor_node)
    workflow.add_node("validator", validator_node)
    workflow.add_node("update_memory", update_memory_node)

    workflow.set_entry_point("planner")

    workflow.add_edge("planner", "lead_extractor")
    workflow.add_edge("lead_extractor", "executor")
    workflow.add_edge("executor", "validator")
    workflow.add_edge("validator", "update_memory")
    workflow.add_edge("update_memory", END)

    return workflow.compile()

graph = build_graph()
