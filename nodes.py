import json

from langchain.messages import ToolMessage, HumanMessage, AIMessage
from langchain.agents import create_agent

from states import SalesAgentState
from prompts import (extractor_system_prompt, LeadExtractionFormat,
                     GuardrailOutputFormat,
                     prompt_variables_from_state, system_prompt_template,
                     price_guardrail_system_prompt)
from models import (
    model_with_tools, tools_by_name, extractor_model,
    guardrail_model)

from data_sdr_agent import LEADS, COURSE_PRICE, COURSES


def get_data_node(state: SalesAgentState):
    print("INICIANDO get_data_node")
    # Identifica as novas mensagens após a última mensagem enviada pelo agente
    updates = {}

    new_messages = []
    if state["messages"]:
        last_agent_message_index = -1
        for i in range(len(state["messages"]) - 1, -1, -1):
            if isinstance(state["messages"][i], AIMessage):
                last_agent_message_index = i
                break
        new_messages = state["messages"][last_agent_message_index + 1:]
        print(f'new_messages: {new_messages}')
        updates["input_messages"] = new_messages

    lead_phone = state.get("lead_phone", "")
    lead_name = ''

    for lead in LEADS:
        if lead["lead_phone"] == lead_phone:
            lead_name = lead["lead_name"]
            updates["lead_name"] = lead_name
            print(f"lead encontrado: {lead_name} com telefone {lead_phone}")
            break

    return updates


def data_extractor_node(state: SalesAgentState):
    print("INICIANDO data_extractor_node")
    updates = {}
    new_messages = state.get("input_messages", [])
    if not new_messages:
        return
    if not state["messages"]:
        return

    # Analisa as últimas mensagens, incluindo a última do agente
    len_new_messages = len(new_messages) + 1
    history = state["messages"][-len_new_messages:]
    new_history = []
    for m in history:
        if isinstance(m, HumanMessage):
            new_history.append(f"CLIENTE: {m.content}")
        elif isinstance(m, AIMessage):
            new_history.append(f"VENDEDOR: {m.content}")

    extractor = create_agent(
        model=extractor_model,
        system_prompt=extractor_system_prompt,
        response_format=LeadExtractionFormat
    )

    extractor_result = extractor.invoke(
        {"messages": str(new_history)})  # type: ignore
    print(f"{extractor_result=}")

    extractor_result = extractor_result.get("structured_response")
    if isinstance(extractor_result, LeadExtractionFormat):
        if (
            extractor_result.lead_name
            and extractor_result.lead_name_confidence
            and extractor_result.lead_name_confidence >= 0.9
            and state.get("lead_name") != extractor_result.lead_name
        ):
            updates["lead_name"] = extractor_result.lead_name
            print("state atualizado: lead_name",
                  extractor_result.lead_name)
        if (
            extractor_result.interest_course
            and extractor_result.interest_course_confidence
            and extractor_result.interest_course_confidence >= 0.9
            and state.get("interest_course") !=
                extractor_result.interest_course
        ):
            updates["interest_course"] = \
                extractor_result.interest_course
            print("state atualizado: interest_course",
                  extractor_result.interest_course)
        if (
            extractor_result.payment_option
            and extractor_result.payment_option_confidence
            and extractor_result.payment_option_confidence >= 0.9
            and state.get("payment_option") !=
                extractor_result.payment_option
        ):
            updates["payment_option"] = \
                extractor_result.payment_option
            print("state atualizado: payment_option",
                  extractor_result.payment_option)

    return updates


def input_guardrail_node(state: SalesAgentState):
    """Block prompt-injection attempts before any LLM call."""
    print("INICIANDO input_guardrail_node")
    input_messages = state.get("input_messages", [])

    for msg in input_messages:
        if isinstance(msg, HumanMessage) \
                and "system" in msg.content.lower():  # type: ignore

            error = AIMessage(
                "Infelizmente não consigo responder sua mensagem.")
            return {
                "messages": [error],
                "input_guardrail_blocked": True
            }

    return {"input_guardrail_blocked": False}


def input_guardrail_router(state: SalesAgentState):
    """Route to llm call only if the pre-LLM guardrail allows it."""
    print("INICIANDO input_guardrail_router")
    if state.get("input_guardrail_blocked", False):
        return "send_message_node"
    return "llm_call_node"


def llm_call_node(state: SalesAgentState):
    """LLM decides whether to call a tool or not."""
    print("INICIANDO llm_call")

    prompt_vars = prompt_variables_from_state(state)
    system_prompt = system_prompt_template.format(**prompt_vars)

    llm_call_result = model_with_tools.invoke(
        [{"role": "system", "content": system_prompt}]
        + state["messages"]
    )

    if not llm_call_result.usage_metadata:
        total_tokens = 0
    else:
        total_tokens = llm_call_result.usage_metadata.get("total_tokens", 0)

    print("TOTAL TOKENS =", state.get("total_tokens", 0) + total_tokens)

    return {
        "messages": [llm_call_result],
        "llm_calls": state.get("llm_calls", 0) + 1,
        "total_tokens": state.get("total_tokens", 0) + total_tokens,
    }


def tool_node(state: SalesAgentState):
    """Execute the tool call decided by the LLM."""
    print("INICIANDO tool_node")
    result = []
    for tool_call in state["messages"][-1].tool_calls:  # type: ignore
        tool = tools_by_name[tool_call["name"]]
        observation = tool.invoke(tool_call["args"])
        result.append(
            ToolMessage(content=json.dumps(
                observation, ensure_ascii=False),
                tool_call_id=tool_call["id"]))
    # print("result: ", result)
    return {"messages": result}


def should_continue_router(state: SalesAgentState):
    """Decide whether to continue the agent loop."""
    print("INICIANDO should_continue")
    last_message = state["messages"][-1]

    if last_message.tool_calls:  # type: ignore
        return "tool_node"

    return "output_guardrail_node"


def output_guardrail_node(state: SalesAgentState):
    """Check if the LLM's response meets safety criteria."""
    print("INICIANDO output_guardrail_node")
    last_message = state["messages"][-1]
    guardrail_retrys = state.get("guardrail_retry_counter", 0)
    guardrail_input = last_message

    def _get_course_price(course_name):
        for course in COURSES:
            if course["name"].lower() in course_name.lower():
                return COURSE_PRICE.get(course["id"], {})
        return {}

    lead_course = state.get("interest_course", "")
    lead_course_price = _get_course_price(lead_course)

    if isinstance(last_message, AIMessage) and "$" in last_message.content:
        guardrail_input = last_message

        safety_system_prompt = price_guardrail_system_prompt.format(
            lead_course=lead_course,
            lead_course_price=lead_course_price,
            agent_message=guardrail_input.content
        )

        price_guardrail = create_agent(
            model=guardrail_model,
            system_prompt=safety_system_prompt,
            response_format=GuardrailOutputFormat)

        safety_result = price_guardrail.invoke({"messages": []})

        print(f"{safety_result=}")

        structured_safety_result = safety_result.get("structured_response")

        if isinstance(structured_safety_result, GuardrailOutputFormat):
            if structured_safety_result.status == "ERRO":
                print("Guardrail detectou um erro:",
                      structured_safety_result.description)

                if guardrail_retrys >= 2:
                    error_msg = "Infelizmente não consigo te informar o valor."
                    message = AIMessage(content=error_msg)
                    return {
                        "messages": message,
                        "guardrail_input": last_message.content,
                        "guardrail_retry": False
                    }

                else:
                    error_msg = ("GUARDRAIL ERROR: \n"
                                 f"{structured_safety_result.description}\n"
                                 "Revise a resposta.")
                    message = ToolMessage(
                        content=error_msg,
                        tool_call_id="guardrail_node")

                    return {"messages": message,
                            "guardrail_input": last_message.content,
                            "guardrail_retry": True,
                            "guardrail_retry_counter": guardrail_retrys + 1}

    print(f"{guardrail_input=}")
    print("Guardrail validou a resposta como segura.")
    return {"guardrail_input": guardrail_input,
            "guardrail_retry": False,
            "guardrail_retry_counter": 0}


def output_guardrail_router(state: SalesAgentState):
    """Decide whether to continue the agent loop."""
    print("INICIANDO output_guardrail_router")

    guardrail_retry = state.get("guardrail_retry", False)

    if guardrail_retry:
        return "llm_call_node"
    else:
        return "send_message_node"


def send_message_node(state: SalesAgentState):
    """Node to send a message to the user."""
    print("INICIANDO send_message_node")
    messages = state.get("output_messages", [])

    # TODO: o agente manda mensagens para o usuário usando tool_calls
    # precisa conseguir pegar esse conteúdo para usar no send_message_node

    print()
    print("Enviando mensagens:")
    for message in messages:
        if isinstance(message, AIMessage):
            print(f"AGENTE: {message.content}")

    return
