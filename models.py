from dotenv import load_dotenv

from langchain.chat_models import init_chat_model
# from langchain.agents import create_agent

# from guardrails import PaymentGuardrailMiddleware
from tools import (get_courses_list, get_course_photos,
                   get_course_payment_options, get_course_start_dates,
                   get_next_available_visit_dates, schedule_visit)


load_dotenv()

tools = [
    get_courses_list,
    get_course_photos,
    get_course_payment_options,
    get_course_start_dates,
    get_next_available_visit_dates,
    schedule_visit
]

guardrails_tools = [
    get_courses_list,
    get_course_payment_options
]

tools_by_name = {tool.name: tool for tool in tools}

guardrails_tools_by_name = {
    guardrails_tools.name: guardrails_tools
    for guardrails_tools in guardrails_tools}

model = init_chat_model("gpt-4o-mini", temperature=0.5)
extractor_model = init_chat_model("gpt-4o-mini", temperature=0.0)
guardrail_model = init_chat_model("gpt-4.1", temperature=0.0)

model_with_tools = model.bind_tools(tools)
# model_with_tools = create_agent(model=model,
#                                 tools=tools,
#                                 middleware=[PaymentGuardrailMiddleware()]
#                                 )

guardrail_model_with_tools = guardrail_model.bind_tools(guardrails_tools)
