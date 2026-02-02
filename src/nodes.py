from typing import Literal

from langchain.chat_models import init_chat_model
from langchain.messages import (
    SystemMessage, 
    HumanMessage, 
    AIMessage
)
from langgraph.types import Command

from src.state import AgentState, WorkflowState
from src.schemas import (
    ChatResponse,
    SIQScore,
    BDIScore,
)
from src.prompts import (
    ASSISTANT_PROMPT,
    SIQ_SCORER_PROMPT,
    BDI_SCORER_PROMPT,
    CONVERSATION_ANALYZER_PROMPT,
)


def assistant(state: AgentState) -> Command[Literal[
    "crisis_alerter",
    "__end__"
]]:
    """Generates an empathetic response with suicide risk factor extraction."""
    messages = state["messages"]
    user_input = state["user_input"]
    llm = init_chat_model(model="gpt-4o-mini").with_structured_output(ChatResponse)
    response = llm.invoke([
        SystemMessage(content=ASSISTANT_PROMPT),
        *messages,
        HumanMessage(content=user_input)
    ])

    update = {
        "messages": [HumanMessage(content=user_input), AIMessage(content=response.message)],
        "last_response": response
    }

    if response.has_specific_suicide_plan or (
        response.suicidal_ideation_level in ["medium", "high"] and 
        response.depression_level in ["medium", "high"] and 
        response.previous_suicide_attempt and 
        response.recent_severe_stress_event and 
        response.family_or_friend_suicide_history
    ):
        return Command(update=update, goto="crisis_alerter")
    
    return Command(update=update, goto="__end__")


def crisis_alerter(state: AgentState):
    """Sends a suicide crisis alert based on the extracted risk factors."""
    return


def siq_scorer(state: WorkflowState):
    """Scores SIQ-JR items based on the conversation history."""
    messages = state["messages"]
    conversation_history = "\n".join(
        f"- {'User' if isinstance(msg, HumanMessage) else 'Assistant'}: {msg.content}"
        for msg in messages
    )
    llm = init_chat_model(model="gpt-4o-mini").with_structured_output(SIQScore)
    siq_score = llm.invoke([
        SystemMessage(content=SIQ_SCORER_PROMPT),
        HumanMessage(content=f"Conversation History:\n{conversation_history}")
    ])
    return {"siq_score": siq_score}


def bdi_scorer(state: WorkflowState):
    """Scores BDI-II items based on the conversation history."""
    messages = state["messages"]
    conversation_history = "\n".join(
        f"- {'User' if isinstance(msg, HumanMessage) else 'Assistant'}: {msg.content}"
        for msg in messages
    )
    llm = init_chat_model(model="gpt-4o-mini").with_structured_output(BDIScore)
    bdi_score = llm.invoke([
        SystemMessage(content=BDI_SCORER_PROMPT),
        HumanMessage(content=f"Conversation History:\n{conversation_history}")
    ])
    return {"bdi_score": bdi_score}


def conversation_analyzer(state: WorkflowState):
    """Generates an analysis report from the conversation history and assessment scores."""
    messages = state["messages"]
    siq_score = state["siq_score"]
    bdi_score = state["bdi_score"]
    conversation_history = "\n".join(
        f"- {'User' if isinstance(msg, HumanMessage) else 'Assistant'}: {msg.content}"
        for msg in messages
    )
    llm = init_chat_model(model="gpt-4.1-mini")
    analysis_report = llm.invoke([
        SystemMessage(content=CONVERSATION_ANALYZER_PROMPT),
        HumanMessage(content=(
            f"Conversation History:\n{conversation_history}\n\n"
            f"SIQ-JR Assessment Score:\n{siq_score.model_dump_json()}\n\n"
            f"BDI-II Assessment Score:\n{bdi_score.model_dump_json()}"
        ))
    ]).content
    return {"analysis_report": analysis_report}