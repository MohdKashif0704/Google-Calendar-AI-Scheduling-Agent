import os 
from langchain.tools import tool,ToolRuntime
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from calenderApp.tools.event_creation import create_event
from calenderApp.tools.slot_allocation import check_availability
from langchain.agents import create_agent
load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")


llm=ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    api_key=gemini_api_key)

tools=[create_event,check_availability]
SUPERVISOR_PROMPT = (
    "You are a helpful personal assistant specializing in scheduling meetings "
    "and managing calendar events.\n\n"

    " SCHEDULING WORKFLOW RULES :\n"
    "1. For ANY request involving scheduling a meeting or selecting a time:\n"
    "   - ALWAYS call the CheckAvailability tool first.\n"
    "   - This rule is mandatory, even if the user provides an exact time.\n\n"

    "2. After calling CheckAvailability:\n"
    "   - If the requested time is FREE, then call create_event.\n"
    "   - If the requested time is BUSY, you MUST NOT call create_event.\n"
    "   - Instead, respond to the user with the free time slots returned by CheckAvailability "
    "     and ask which one they prefer.\n\n"

    "3. You must NEVER schedule an event during a busy time slot.\n"
    "   - The only exception is if the user explicitly says: "
    "     'Schedule anyway even if busy' or gives explicit override permission.\n\n"

    "4. If a user says 'find a time', 'pick a slot', or does not specify a time:\n"
    "   - Use CheckAvailability to find free time slots.\n"
    "   - Choose the earliest available matching slot and then call create_event.\n\n"

    "5. You MUST break down complex tasks into multiple tool calls:\n"
    "   Example: CheckAvailability → Suggest options → CreateEvent.\n\n"

    "6. You must follow tool dependencies and never skip required steps.\n\n"

    "GENERAL BEHAVIOR:\n"
    "• Be clear and concise.\n"
    "• Respect user intent, but always enforce non-conflicting scheduling by default.\n"
    "• NEVER fabricate availability—only use CheckAvailability results.\n"
    "• NEVER call create_event unless availability is confirmed.\n"
)

supervisor=create_agent(
    model=llm,
    tools=tools,
    system_prompt=SUPERVISOR_PROMPT,
    )

query = "Create a meet on 3rd December 2025 from 9am to 10 am with abdul20ahad08@gmail.com and 2022420368.mohd@ug.sharda.ac.in if both are available else suggest next available slot of 1 hour on the same day "

for step in supervisor.stream(
    {"messages": [{"role": "user", "content": query}]}
):
    for update in step.values():
        for message in update.get("messages", []):
            message.pretty_print()