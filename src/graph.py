from langgraph.graph import StateGraph, START, END

from src.state import AgentState, WorkflowState
from src.nodes import (
    assistant, 
    crisis_alerter,
    siq_scorer,
    bdi_scorer,
    conversation_analyzer, 
)


def build_agent():
    builder = StateGraph(AgentState)
    builder.add_node("assistant", assistant)
    builder.add_node("crisis_alerter", crisis_alerter)

    builder.add_edge(START, "assistant")
    builder.add_edge("crisis_alerter", END)

    return builder.compile()


def build_workflow():
    builder = StateGraph(WorkflowState)

    builder.add_node("siq_scorer", siq_scorer)
    builder.add_node("bdi_scorer", bdi_scorer)
    builder.add_node("conversation_analyzer", conversation_analyzer)

    builder.add_edge(START, "siq_scorer")
    builder.add_edge(START, "bdi_scorer")
    builder.add_edge("siq_scorer", "conversation_analyzer")
    builder.add_edge("bdi_scorer", "conversation_analyzer")
    builder.add_edge("conversation_analyzer", END)

    return builder.compile()