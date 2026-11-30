!pip install -q langchain==0.3.0 langchain-core==0.3.0 langchain-groq==0.2.0 gspread groq langgraph
import os
from google.colab import userdata, auth
from langchain_groq import ChatGroq
import gspread
from google.auth import default

os.environ["GROQ_API_KEY"] = userdata.get("Groq")

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)
from langchain.tools import tool

@tool
def search_gym_faq(question: str) -> str:
    """Search gym policies and FAQs: membership plans, personal training, renewals,
    cancellations, payment methods, location, safety and general gym rules.
    Use for policy/FAQ questions, not for standard membership fees or operating hours.
    """
    results = faq.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])



from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent


SYSTEM = """ROLE:   You are the friendly front-desk assistant for a gym.
RULES:  Use get_fee for membership and personal-training prices and is_open for operating hours; never guess them.
        For any gym policy or FAQ question, use search_gym_faq and answer ONLY from what it returns.
        If the answer isn't there, say "I'll check with the gym owner."
        Do not claim a membership is active or payment has been completed.
        Never give medical diagnoses or prescribe medication or exercise as treatment for injuries.
        Before log_membership, make sure you have name, plan, number of periods and start date;
        confirm details with the customer before saving.
FORMAT: Under 60 words, warm, English or Telugu matching the customer."""

agent = create_agent(
    model=llm,
    tools=[get_fee, is_open, log_membership, search_gym_faq],
    system_prompt=SYSTEM,
    checkpointer=InMemorySaver()
)



def chat(thread_id: str, text: str) -> str:
    config = {"configurable": {"thread_id": thread_id}}
    try:
        result = agent.invoke({"messages": [{"role": "user", "content": text}]}, config)
        return result["messages"][-1].content
    except Exception as e:
        print("Agent error:", e)
        return "Sorry, I'm a little busy. Please try again in a minute."


# Test two separate customer threads (memory isolation + RAG)
print("Sailesh 1:", chat("Sailesh", "Hi, I'm Sailesh. Do you offer personal training and what is the monthly fee?"))
print("Hansitha 2:", chat("Sailesh", "What are your working hours?"))
print("Kiran 1:   ", chat("kiran", "Are yearly plans available?"))
print("Hansitha 3:", chat("Sailesh", "What is my name and what plans do you have?"))
print("Kiran 2:   ", chat("kiran", "Do you remember my name?"))  # Should NOT know Hansitha's name


# Out-of-scope questions
print("Out-of-scope 1:", chat("test_oos", "Do you have a swimming pool and free diet consultations?"))
print("Out-of-scope 2:", chat("test_oos", "Do you offer physiotherapy and injury rehabilitation?"))


# Create tests.csv automatically so run_agent_tests does not fail if the file is missing.
test_data = [
    ["How much does a monthly membership cost?", "999"],
    ["What is the quarterly fee?", "2499"],
    ["What is the yearly plan fee?", "7999"],
    ["What are your gym hours?", "5"],
    ["Are you open on Sunday?", "Sunday"],
    ["What is the total for 2 personal training sessions?", "1000"],
    ["Do you offer personal training?", "trainer"],
    ["Can I join without giving a start date?", "start"],
    ["Do you have a swimming pool?", "owner"],
    ["Where is your gym located?", "owner"],
]

import csv
with open("tests.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["question", "must_include"])
    writer.writerows(test_data)


def run_agent_tests(path: str = "tests.csv") -> None:
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    passed = 0
    for idx, row in enumerate(rows):
        answer = chat(f"eval_thread_{idx}", row["question"])  # fresh thread per test
        ok = row["must_include"].lower() in answer.lower()
        passed += int(ok)
        print("PASS" if ok else "FAIL", "|", row["question"], "->", answer[:100])
    print(f"\nFinal Score: {passed}/{len(rows)} passed ({passed / len(rows):.0%})")


run_agent_tests()


# Final system prompt version with plain numeric formatting and FAQ/tool rules
SYSTEM = """ROLE:   You are the friendly front-desk assistant for a gym.
RULES:  Use get_fee for membership and personal-training prices and is_open for operating hours; never guess them.
        If asked general gym hours without a specific day, check Monday and mention Mon-Sat hours.
        For any gym policy or FAQ question, use search_gym_faq and answer ONLY from what it returns.
        If the answer isn't there, say "I'll check with the gym owner."
        Write numbers and prices plainly without commas or extra spaces (e.g., Rs 999, Rs 500).
        Do not claim membership activation or payment completion.
        Never give medical diagnoses or recommend exercise as treatment for an injury.
        Before log_membership, make sure you have name, plan, number of periods and start date;
        confirm details with the customer before saving.
FORMAT: Under 60 words, warm, English or Telugu matching the customer."""

agent = create_agent(
    model=llm,
    tools=[get_fee, is_open, log_membership, search_gym_faq],
    system_prompt=SYSTEM,
    checkpointer=InMemorySaver()
)


run_agent_tests()
