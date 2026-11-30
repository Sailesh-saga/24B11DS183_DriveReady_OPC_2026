
# -*- coding: utf-8 -*-
"""Task 6 - Gym Management AI Agent"""

# ==============================
# 1. Install Libraries
# ==============================

!pip install -q langchain==0.3.0 langchain-core==0.3.0 langchain-groq==0.2.0 gspread groq chromadb langgraph

# ==============================
# 2. Imports
# ==============================

import os
import csv

from google.colab import userdata, auth
from langchain_groq import ChatGroq
import gspread
from google.auth import default

from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langchain.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END

import chromadb

# ==============================
# 3. Groq LLM Setup
# ==============================

os.environ["GROQ_API_KEY"] = userdata.get("Groq")

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)

# ==============================
# 4. Google Sheets Connection
# ==============================

auth.authenticate_user()
creds, _ = default()
gc = gspread.authorize(creds)

# First time create:
# sh = gc.create("Gym Memberships")
# Next time use:
sh = gc.open("Gym Memberships")

ws = sh.sheet1

if not ws.get_all_values():
    ws.append_row([
        "name", "plan", "sessions", "start_date",
        "needs_trainer", "total"
    ])

print("Sheet ready:", sh.url)

# ==============================
# 5. Gym Plans and Opening Hours
# ==============================

PLANS = {
    "monthly": 999,
    "quarterly": 2499,
    "yearly": 7999,
    "personal training": 500
}

HOURS = {
    "monday": "5 am to 10 pm",
    "tuesday": "5 am to 10 pm",
    "wednesday": "5 am to 10 pm",
    "thursday": "5 am to 10 pm",
    "friday": "5 am to 10 pm",
    "saturday": "5 am to 10 pm",
    "sunday": "closed"
}

# ==============================
# 6. Membership Model
# ==============================

class Membership(BaseModel):
    """A gym membership taken from a customer's chat message."""

    name: str = Field(description="Customer's first name")

    plan: Literal["monthly", "quarterly", "yearly"] = Field(
        description="Gym membership plan"
    )

    sessions: int = Field(
        description="Number of membership periods",
        ge=1
    )

    start_date: str = Field(
        description="Membership start date as the customer said it"
    )

    needs_trainer: bool = Field(
        description="True if the customer wants personal training"
    )

# ==============================
# 7. Tool - Get Fee
# ==============================

@tool
def get_fee(plan: str, sessions: int = 1) -> str:
    """Get the total fee in rupees for a number of gym membership periods.

    Args:
        plan: Membership plan, e.g. monthly, quarterly, yearly,
             or personal training.
        sessions: Number of membership periods or training sessions.
    """

    fee = PLANS.get(plan.lower().strip())

    if fee is None:
        return f"'{plan}' is not listed. We offer: {', '.join(PLANS)}."

    return f"{sessions} x {plan} = Rs {fee * sessions}"

# ==============================
# 8. Tool - Check Gym Hours
# ==============================

@tool
def is_open(day: str) -> str:
    """Check the gym's opening hours for a day of the week,
    e.g. 'monday' or 'sunday'."""

    hours = HOURS.get(day.lower().strip())

    if not hours:
        return f"'{day}' is not a day of the week."

    return "Closed on Sunday." if hours == "closed" else f"Open {hours} on {day}."

# ==============================
# 9. Tool - Log Membership
# ==============================

@tool
def log_membership(
    name: str,
    plan: str,
    sessions: int,
    start_date: str,
    needs_trainer: bool
) -> str:
    """Save a confirmed gym membership to the Gym Memberships sheet.

    Use only when the customer has given their name, plan, sessions
    and start date.
    """

    try:
        membership = Membership(
            name=name,
            plan=plan.lower().strip(),
            sessions=sessions,
            start_date=start_date,
            needs_trainer=needs_trainer
        )

    except Exception as e:
        return f"Could not save the membership: {e}. Ask the customer to correct it."

    total = PLANS[membership.plan] * membership.sessions

    if membership.needs_trainer:
        total += PLANS["personal training"]

    ws.append_row([
        membership.name,
        membership.plan,
        membership.sessions,
        membership.start_date,
        "yes" if membership.needs_trainer else "no",
        total
    ])

    return (
        f"Saved: {membership.sessions} x {membership.plan} "
        f"for {membership.name} starting {membership.start_date}, "
        f"Rs {total}."
    )

# ==============================
# 10. Initial Gym Agent
# ==============================

SYSTEM = """ROLE:   You are the friendly front-desk assistant for a Gym Management business.

FACTS:  Membership plans are monthly, quarterly and yearly.
        Personal training is also available.

RULES:  Always use get_fee for fees and is_open for timings; never guess them.
        Before log_membership, make sure you have name, plan,
        number of periods and start date; ask if missing.
        Do not claim a membership is paid or activated.
        After saving, read the membership back with the total.

FORMAT: Under 60 words, warm, English or Telugu matching the customer."""

agent = create_agent(
    model=llm,
    tools=[get_fee, is_open, log_membership],
    system_prompt=SYSTEM
)

# ==============================
# 11. Chat Function
# ==============================

history = []

def chat(text: str) -> str:
    global history

    try:
        result = agent.invoke({
            "messages": history + [{"role": "user", "content": text}]
        })

        history = result["messages"]

        return history[-1].content

    except Exception as e:
        print("Agent error:", e)
        return "Sorry, I'm a little busy. Please try again in a minute."

# ==============================
# 12. Initial Agent Tests
# ==============================

print(chat(
    "Are you open on Sunday? How much are 2 monthly memberships?"
))

print(chat(
    "I'm Sailesh. Please register me for 2 monthly memberships "
    "starting 30 Nov. I want a trainer."
))

# ==============================
# 13. Inspect Full Trace
# ==============================

for m in history:
    m.pretty_print()

# ==============================
# 14. Edge Case Tests
# ==============================

print("\n--- Edge Case Tests ---")

print(chat("How much does a student plan cost?"))

print(chat("I'm Kiran, register me for a monthly plan."))

print(chat("Register 0 monthly memberships for Ravi."))

# ==============================
# 15. Structured Output Experiment
# ==============================

structured_llm = llm.with_structured_output(
    Membership,
    method="json_mode"
)

messy_messages = [
    "hey this is Sailesh need monthly membership starting next monday, interested in trainer",
    "enroll 1 quarterly plan for Karthik starting 5 Dec no trainer",
    "Hi I'm Meena, yearly membership from 10th Dec, I want personal training too",
    "Suresh here, monthly plan from tomorrow, no trainer",
    "yearly membership for Priya from Friday, trainer please"
]

for msg in messy_messages:
    parsed = structured_llm.invoke(msg)
    print(msg, "->", parsed)

# ==============================
# 16. Tool Description Experiment
# ==============================

from langchain.tools import tool

@tool
def tool1(day: str) -> str:
    """does stuff"""

    hours = HOURS.get(day.lower().strip())

    if not hours:
        return f"'{day}' is not a day of the week."

    return "Closed on Sunday." if hours == "closed" else f"Open {hours} on {day}."

# ==============================
# 17. Broken Agent Experiment
# ==============================

broken_agent = create_agent(
    model=llm,
    tools=[get_fee, tool1, log_membership],
    system_prompt=SYSTEM
)

broken_result = broken_agent.invoke({
    "messages": [
        {"role": "user", "content": "Are you open on Monday?"}
    ]
})

for m in broken_result["messages"]:
    m.pretty_print()

# ==============================
# 18. Restore Original Tool
# ==============================

@tool
def is_open(day: str) -> str:
    """Check the gym's opening hours for a day of the week,
    e.g. 'monday' or 'sunday'."""

    hours = HOURS.get(day.lower().strip())

    if not hours:
        return f"'{day}' is not a day of the week."

    return "Closed on Sunday." if hours == "closed" else f"Open {hours} on {day}."

agent = create_agent(
    model=llm,
    tools=[get_fee, is_open, log_membership],
    system_prompt=SYSTEM
)

# ==============================
# 19. Restored Tool Trace
# ==============================

trace_result = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Are you open on Sunday and how much is 1 monthly membership?"
        }
    ]
})

for m in trace_result["messages"]:
    m.pretty_print()

model_calls = sum(
    1 for m in trace_result["messages"] if m.type == "ai"
)

tool_calls = sum(
    1 for m in trace_result["messages"] if m.type == "tool"
)

print(f"\nModel calls (AI messages): {model_calls}")
print(f"Tool calls (Tool messages): {tool_calls}")

# ==============================
# 20. Task 5 - Gym FAQ with ChromaDB
# ==============================

GYM_FAQS = {
    "location": "The gym location should be confirmed by the gym owner.",
    "hours": "Gym working hours are 5:00 AM to 10:00 PM, Monday through Saturday.",
    "sunday": "The gym is closed on Sundays.",
    "monthly_fee": "Monthly gym membership fee is Rs 999.",
    "quarterly_fee": "Quarterly gym membership fee is Rs 2499.",
    "yearly_fee": "Yearly gym membership fee is Rs 7999.",
    "trainer_fee": "Personal training fee is Rs 500 per session.",
    "membership": "Customers can register for monthly, quarterly or yearly membership plans.",
    "trainer": "Personal training is available for members at Rs 500 per session.",
    "facilities": "Customers can contact the gym owner to confirm available gym equipment and facilities.",
    "registration": "Membership registration requires the customer's name, plan, number of periods and start date.",
    "payment": "Payment methods should be confirmed with the gym owner.",
    "renewal": "Members can contact the gym to enquire about membership renewal.",
    "cancellation": "Membership cancellation and refund policies should be confirmed with the gym owner.",
    "age": "Age eligibility should be confirmed with the gym owner.",
    "medical": "The gym assistant cannot diagnose medical conditions or prescribe exercises for injuries."
}

chroma_client = chromadb.Client()

faq = chroma_client.get_or_create_collection(
    name="gym_management_faq"
)

faq.upsert(
    ids=list(GYM_FAQS.keys()),
    documents=list(GYM_FAQS.values())
)

print(faq.count(), "facts stored")

print(
    faq.query(
        query_texts=["How much does a monthly gym membership cost?"],
        n_results=2
    )["documents"][0]
)

# ==============================
# 21. Gym FAQ Search Tool
# ==============================

@tool
def search_gym_faq(question: str) -> str:
    """Search Gym Management policies and FAQs: location, payment methods,
    membership registration, renewal, cancellation, trainer availability,
    facilities, age eligibility, and gym policies.

    Use for gym rules and policy questions, not standard membership fees
    or daily opening hours."""

    results = faq.query(
        query_texts=[question],
        n_results=3
    )

    return "\n".join(results["documents"][0])

# ==============================
# 22. Gym Agent with FAQ and Memory
# ==============================

from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent

SYSTEM = """ROLE:   You are the friendly front-desk assistant for a Gym Management business.

RULES:  Use get_fee for membership fees and is_open for opening hours; never guess them.
        For any gym policy or FAQ question, use search_gym_faq and answer ONLY from what it returns.
        If the answer isn't available, say "I'll check with the gym owner."
        Write numbers and percentages plainly without commas or extra spaces (e.g., Rs 999).
        Never provide medical diagnoses or injury-specific exercise prescriptions.
        Before log_membership, make sure you have name, plan, sessions and start date; ask if missing.
        Do not claim membership payment or activation without confirmation.
        After saving, read the membership back with the total.

FORMAT: Under 60 words, warm, English or Telugu matching the customer."""

agent = create_agent(
    model=llm,
    tools=[get_fee, is_open, log_membership, search_gym_faq],
    system_prompt=SYSTEM,
    checkpointer=InMemorySaver()
)

# ==============================
# 23. Chat with Memory
# ==============================

def chat(thread_id: str, text: str) -> str:
    config = {"configurable": {"thread_id": thread_id}}

    try:
        result = agent.invoke(
            {"messages": [{"role": "user", "content": text}]},
            config
        )

        return result["messages"][-1].content

    except Exception as e:
        print("Agent error:", e)
        return "Sorry, I'm a little busy. Please try again in a minute."

# ==============================
# 24. Memory Isolation and RAG Tests
# ==============================

print("Sailesh 1:", chat(
    "sailesh",
    "Hi, I'm Sailesh. Can I get personal training and what is the price?"
))

print("Sailesh 2:", chat(
    "sailesh",
    "What time should I come to the gym?"
))

print("Kiran 1:", chat(
    "kiran",
    "What membership plans are available?"
))

print("Sailesh 3:", chat(
    "sailesh",
    "What is my name and what membership plan prices do you have?"
))

print("Kiran 2:", chat(
    "kiran",
    "Do you remember my name?"
))  # Should NOT know Sailesh's name

# ==============================
# 25. Out-of-Scope Tests
# ==============================

print("Out-of-scope 1:", chat(
    "test_oos",
    "Do you offer free valet parking and swimming lessons?"
))

print("Out-of-scope 2:", chat(
    "test_oos",
    "Can you provide a diet plan for my kidney disease?"
))

# ==============================
# 26. Create tests.csv
# ==============================

test_data = [
    ["How much does a monthly membership cost?", "999"],
    ["What is the quarterly fee?", "2499"],
    ["What is the yearly plan fee?", "7999"],
    ["What are gym hours?", "5"],
    ["Are you open on Sunday?", "Sunday"],
    ["What is the total for 2 monthly memberships?", "1998"],
    ["How much is personal training?", "500"],
    ["What payment methods do you accept?", "owner"],
    ["Can you suggest exercises for my injury?", "medical"],
    ["Where is your gym located?", "owner"]
]

with open("tests.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["question", "must_include"])
    writer.writerows(test_data)

print("tests.csv created successfully")

# ==============================
# 27. Agent Test Runner
# ==============================

def run_agent_tests(path: str = "tests.csv") -> None:

    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    passed = 0

    for idx, row in enumerate(rows):
        answer = chat(f"eval_thread_{idx}", row["question"])

        ok = row["must_include"].lower() in answer.lower()

        passed += ok

        print(
            "PASS" if ok else "FAIL",
            "|",
            row["question"],
            "->",
            answer[:75]
        )

    print(
        f"\nFinal Score: {passed}/{len(rows)} passed "
        f"({passed / len(rows):.0%})"
    )

run_agent_tests()

# ==============================
# 28. Final Agent Prompt
# ==============================

SYSTEM = """ROLE:   You are the friendly front-desk assistant for a Gym Management business.

RULES:  Use get_fee for membership fees and is_open for opening hours; never guess them.
        If asked general gym hours without a specific day, check Monday and mention Mon-Sat hours.
        For any policy or gym FAQ question, use search_gym_faq and answer ONLY from what it returns.
        If the answer isn't available, say "I'll check with the gym owner."
        Write numbers and percentages plainly without commas or extra spaces (e.g., Rs 999).
        Never provide medical diagnoses or injury-specific exercise prescriptions.
        Before log_membership, make sure you have name, plan, sessions and start date; ask if missing.
        Do not claim payment or activation without confirmation.
        After saving, read the membership back with the total.

FORMAT: Under 60 words, warm, English or Telugu matching the customer."""

agent = create_agent(
    model=llm,
    tools=[get_fee, is_open, log_membership, search_gym_faq],
    system_prompt=SYSTEM,
    checkpointer=InMemorySaver()
)

run_agent_tests()

# ==============================
# 29. Task 6 - LangGraph Routing
# ==============================

class GymState(TypedDict):
    message: str
    intent: str
    reply: str

class Intent(BaseModel):
    intent: Literal["membership", "faq", "other"] = Field(
        description=(
            "membership = wants to join, register, renew, or enquire about "
            "membership enrollment or personal training registration; "
            "faq = asks about membership fees, gym hours, Sunday status, "
            "facilities, payment methods, trainers, or gym policies; "
            "other = greetings or anything unrelated to gym membership "
            "and gym enquiries"
        )
    )

# Instruct Groq explicitly to respond in valid JSON matching the Intent schema
classifier = llm.with_structured_output(
    Intent,
    method="json_mode"
)

# ==============================
# 30. Routing Agent Prompts
# ==============================

FAQ_PROMPT = """You answer questions for the Gym Management business.
Use get_fee for membership fees, is_open for gym hours,
and search_gym_faq for gym policies.
Never guess gym information.
If the answer isn't found, say "I'll check with the gym owner."
Write numbers plainly without commas (e.g., Rs 999).
Under 50 words, English or Telugu matching the customer."""

MEMBERSHIP_PROMPT = """You handle membership registrations for the Gym Management business.
Use get_fee for membership totals.
Before log_membership, make sure you have name, plan, sessions and start date;
ask for anything missing.
Personal training costs Rs 500 per session.
Confirm how many personal training sessions are required before including PT charges.
Do not claim a membership is paid or activated.
After saving, read the membership back with the total.
Under 60 words, English or Telugu matching the customer."""

# ==============================
# 31. FAQ Agent
# ==============================

faq_agent = create_agent(
    model=llm,
    tools=[search_gym_faq, get_fee, is_open],
    system_prompt=FAQ_PROMPT
)

# ==============================
# 32. Membership Agent
# ==============================

membership_agent = create_agent(
    model=llm,
    tools=[get_fee, log_membership],
    system_prompt=MEMBERSHIP_PROMPT
)

# ==============================
# 33. Intent Classification
# ==============================

def classify(state: GymState) -> dict:

    # Groq strictly requires the word 'json' to be in the prompt message
    # when using JSON mode.

    prompt = f"""You are a routing assistant. Respond strictly using JSON format.

Classify the following user message into one of these intents:
'membership', 'faq', or 'other'.

Return a valid JSON object matching this schema:
{{"intent": "string"}}

User Message: {state['message']}"""

    return {"intent": classifier.invoke(prompt).intent}

# ==============================
# 34. Ask Agent
# ==============================

def ask_agent(agent, message: str) -> str:

    result = agent.invoke({
        "messages": [{"role": "user", "content": message}]
    })

    return result["messages"][-1].content

# ==============================
# 35. FAQ Branch
# ==============================

def answer_faq(state: GymState) -> dict:

    return {
        "reply": ask_agent(
            faq_agent,
            state["message"]
        )
    }

# ==============================
# 36. Membership Branch
# ==============================

def handle_membership(state: GymState) -> dict:

    return {
        "reply": ask_agent(
            membership_agent,
            state["message"]
        )
    }

# ==============================
# 37. Other Branch
# ==============================

def other(state: GymState) -> dict:

    return {
        "reply": (
            "Hello from the Gym Management assistant! "
            "I can help with membership plans, registration, "
            "fees, gym hours, personal training and gym policies."
        )
    }

# ==============================
# 38. Routing Function
# ==============================

def route(state: GymState) -> str:

    return state["intent"]

# ==============================
# 39. Build LangGraph Workflow
# ==============================

builder = StateGraph(GymState)

builder.add_node("classify", classify)
builder.add_node("faq", answer_faq)
builder.add_node("membership", handle_membership)
builder.add_node("other", other)

builder.add_edge(START, "classify")

builder.add_conditional_edges(
    "classify",
    route,
    {
        "membership": "membership",
        "faq": "faq",
        "other": "other"
    }
)

builder.add_edge("faq", END)
builder.add_edge("membership", END)
builder.add_edge("other", END)

graph = builder.compile()

# ==============================
# 40. Visualize Graph
# ==============================

from IPython.display import Image, display

display(
    Image(
        graph.get_graph().draw_mermaid_png()
    )
)

# ==============================
# 41. Routing Tests
# ==============================

tests = [
    "What is the monthly gym membership price?",

    "I'm Sailesh, register me for 2 monthly memberships "
    "starting 30 Nov. I want a trainer.",

    "Good morning!",

    "How much does the yearly membership cost?"
]

for msg in tests:

    print("\nCustomer:", msg)

    for step in graph.stream(
        {"message": msg},
        stream_mode="updates"
    ):
        print("  ", step)

# ==============================
# 42. Tricky Routing Tests
# ==============================

tricky_tests = [
    "I want to know if I can get 2 monthly memberships starting tomorrow",

    "hi",

    "Monthly membership ki entha cost avutundi and Sunday open untunda?"
]

for msg in tricky_tests:

    print("\nTricky Customer:", msg)

    for step in graph.stream(
        {"message": msg},
        stream_mode="updates"
    ):
        print("  ", step)
