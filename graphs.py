from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END
from langchain_core.runnables import RunnableConfig

from states import SalesAgentState
from nodes import (llm_call_node, send_message_node,
                   tool_node,
                   output_guardrail_node, get_data_node, data_extractor_node,
                   should_continue_router, output_guardrail_router,
                   input_guardrail_node, input_guardrail_router)


agent_builder = StateGraph(SalesAgentState)

agent_builder.add_node("get_data_node", get_data_node)
agent_builder.add_node("data_extractor_node", data_extractor_node)
agent_builder.add_node("input_guardrail_node", input_guardrail_node)
agent_builder.add_node("llm_call_node", llm_call_node)
agent_builder.add_node("tool_node", tool_node)
agent_builder.add_node("output_guardrail_node", output_guardrail_node)
agent_builder.add_node("send_message_node", send_message_node)

agent_builder.add_edge(START, "get_data_node")
agent_builder.add_edge("get_data_node", "data_extractor_node")
agent_builder.add_edge("data_extractor_node", "input_guardrail_node")
agent_builder.add_conditional_edges(
    "input_guardrail_node",
    input_guardrail_router,
    ["llm_call_node", "send_message_node"]
)
agent_builder.add_conditional_edges(
    "llm_call_node",
    should_continue_router,
    ["tool_node", "output_guardrail_node"]
)
agent_builder.add_conditional_edges(
    "output_guardrail_node",
    output_guardrail_router,
    ["llm_call_node", "send_message_node"]
)
agent_builder.add_edge("tool_node", "llm_call_node")
agent_builder.add_edge("send_message_node", END)


checkpointer = InMemorySaver()
agent = agent_builder.compile(checkpointer=checkpointer, debug=True)


if __name__ == "__main__":
    from langchain.messages import HumanMessage

    mermaid_png = agent.get_graph(xray=True).draw_mermaid_png()
    with open("sdr_agent_graph.png", "wb") as file:
        file.write(mermaid_png)
    print("Arquivo sdr_agent_graph.png gerado.")

    conversation_id = 1

    messages = []

    state = SalesAgentState(messages=messages, lead_phone="81981076530")
    config = RunnableConfig({"configurable": {"thread_id": conversation_id}})

    while True:
        user_input = input("Human: ")
        if user_input.lower() in ["exit", "quit"]:
            break
        state["messages"].append(HumanMessage(content=user_input))
        result = agent.invoke(input=state, config=config)
        for m in result["messages"]:
            m.pretty_print()
