from typing_extensions import NotRequired
from datetime import datetime

# from langchain.agents import AgentState
from langgraph.graph.message import AnyMessage, MessagesState


class SalesAgentState(MessagesState):
    lead_name: NotRequired[str]
    lead_phone: NotRequired[str]
    interest_course: NotRequired[str]
    payment_option: NotRequired[str]
    visit_scheduled: NotRequired[datetime]
    llm_calls: NotRequired[int]
    total_tokens: NotRequired[int]
    guardrail_input: NotRequired[str]
    guardrail_retry: NotRequired[bool]
    guardrail_retry_counter: NotRequired[int]
    pre_llm_guardrail_blocked: NotRequired[bool]
    input_messages: NotRequired[list[AnyMessage]]
    output_messages: NotRequired[list[AnyMessage]]
