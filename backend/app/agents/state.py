from typing import TypedDict, Annotated, Sequence
import operator
from langchain_core.messages import BaseMessage

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    user_id: int
    conversation_id: int
    plan: str
    past_steps: Annotated[Sequence[tuple], operator.add]
    final_response: str
    lead_extracted: bool
    user_profile_summary: str
