import csv
import logging
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_groq import ChatGroq

load_dotenv()
log = logging.getLogger("gymnex")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
llm = ChatGroq(model=MODEL, temperature=0.2, max_retries=2)

# Demo reference data. In the full GYMNEX application, read current values
# from the SQLAlchemy database instead of treating this dictionary as source of truth.
PLANS = {
    "monthly essential": {"price": 2500, "days": 30, "features": "Gym floor and locker access"},
    "quarterly pro": {"price": 6500, "days": 90, "features": "3-month transformation and 2 PT assessments"},
    "half-yearly elite": {"price": 11500, "days": 180, "features": "Performance membership, steam and sauna"},
    "annual platinum": {"price": 19999, "days": 365, "features": "VIP, priority PT and freeze option"},
}

GYM_HOURS = {
    "mon": "05:30-22:30", "tue": "05:30-22:30", "wed": "05:30-22:30",
    "thu": "05:30-22:30", "fri": "05:30-22:30", "sat": "05:30-22:30",
    "sun": "07:00-14:00",
}

FAQS = {
    "location": "GYMNEX Fitness Studio is on MG Road, Bengaluru, Karnataka.",
    "hours": "Monday to Saturday 05:30 AM to 10:30 PM; Sunday 07:00 AM to 02:00 PM.",
    "payment": "Payment status must be verified from the gym database or payment provider. Never assume a payment succeeded from a member's statement.",
    "freeze": "Annual Platinum members may request a membership freeze of up to 30 days with 48-hour notice, subject to gym policy and approval.",
    "refund": "Memberships are non-refundable after 7 days. Medical refund requests require Owner approval.",
    "safety": "Members should clean equipment after use, use spotters for heavy lifts, and report damaged machines immediately.",
    "locker": "Day-use lockers must be cleared before closing.",
}

@tool
def get_plan_details(plan_name: str) -> str:
    """Look up the official demo membership plan price, duration and features."""
    key = plan_name.strip().lower()
    plan = PLANS.get(key)
    if not plan:
        return "Plan not found. Available plans: " + ", ".join(PLANS)
    return f"{key.title()}: Rs {plan['price']}, {plan['days']} days. {plan['features']}."

@tool
def check_gym_hours(day: str) -> str:
    """Check gym opening hours for a weekday name or 3-letter abbreviation."""
    key = day.strip().lower()[:3]
    if key not in GYM_HOURS:
        return "Invalid day. Please use Monday through Sunday."
    return f"{key.title()}: {GYM_HOURS[key]}"

@tool
def search_gym_faq(query: str) -> str:
    """Find a relevant gym policy or FAQ using simple keyword matching."""
    words = set(query.lower().replace("?", " ").split())
    scored=[]
    for key, answer in FAQS.items():
        score=len(words & set((key + " " + answer).lower().split()))
        if score: scored.append((score, answer))
    scored.sort(reverse=True)
    return "\n".join(answer for _,answer in scored[:3]) if scored else "No matching FAQ found. Check the official gym policy records."

def save_member_request_csv(member: dict, path: str = "data/member_requests.csv") -> None:
    """Append an Owner-approved demo member request to a local CSV file."""
    target=Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fields=["name", "email", "phone", "plan", "fitness_goal", "total"]
    exists=target.exists() and target.stat().st_size > 0
    with target.open("a", newline="", encoding="utf-8") as f:
        writer=csv.DictWriter(f, fieldnames=fields)
        if not exists: writer.writeheader()
        writer.writerow({key: member.get(key, "") for key in fields})
    log.info("approved demo member request saved")


def notify_owner(message: str) -> None:
    """Log an owner notification. Add a verified email/SMS integration in the real app if required."""
    log.info("owner notification requested (message omitted from logs for privacy)")
