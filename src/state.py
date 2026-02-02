from typing import TypedDict, Annotated, Sequence

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

from src.schemas import (
    ChatResponse,
    SIQScore,
    BDIScore,
)


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    user_input: str
    last_response: ChatResponse


class WorkflowState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    siq_score: SIQScore
    bdi_score: BDIScore
    analysis_report: str