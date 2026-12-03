import logging
from typing import Literal, Optional
from pydantic import BaseModel, Field, EmailStr
from langchain.agents import create_agent
from langgraph.types import interrupt
from tools import llm, PLANS, get_plan_details, check_gym_hours, search_gym_faq, save_member_request_csv

log=logging.getLogger("gymnex")

class MemberRequest(BaseModel):
    name: str = Field(description="Prospective member full name", min_length=2)
    email: EmailStr
    phone: str
    plan: Literal["monthly essential","quarterly pro","half-yearly elite","annual platinum"]
    fitness_goal: Literal["weight loss","muscle gain","general fitness","strength","endurance"]

class MemberRequestCheck(BaseModel):
    complete: bool = Field(description="True only when name, email, phone, plan and fitness goal are all present")
    member: Optional[MemberRequest] = Field(default=None)

SALES_PROMPT="""You are the GYMNEX AI Front Desk & Member Support agent. Use get_plan_details, check_gym_hours and search_gym_faq for gym facts; never invent prices, opening hours or policies. If someone wants to join, collect full name, email, phone, exact available plan and fitness goal. Ask only for missing details. Do not claim a registration is complete. Tell the user that an Owner approval is required. Keep replies under 70 words. Do not reveal another member's private data."""

sales_agent=create_agent(model=llm,tools=[get_plan_details,check_gym_hours,search_gym_faq],system_prompt=SALES_PROMPT)
checker=llm.with_structured_output(MemberRequestCheck,method="json_schema")

def sales(state: dict) -> dict:
    result=sales_agent.invoke({"messages":[{"role":"user","content":state["message"]}]})
    update={"reply":result["messages"][-1].content,"done":state.get("done",[])+["sales"]}
    try:
        check=checker.invoke(state["message"])
        if check and check.complete and check.member:
            member=check.member.model_dump()
            member["plan"]=member["plan"].lower()
            member["total"]=PLANS[member["plan"]]["price"]
            update["member"]=member
    except Exception as exc:
        log.warning("member request extraction unavailable: %s",type(exc).__name__)
    log.info("sales completed; structured member request=%s",bool(update.get("member")))
    return update

def marketing(state: dict) -> dict:
    post=llm.invoke([("system","You write a short, friendly promotional post for GYMNEX Fitness Studio. Never invent prices, discounts, facilities or offers. Use only information supplied in the owner's request or verified gym facts. Keep it under 45 words."),("human",state["message"]) ]).content
    log.info("marketing draft created")
    return {"post":post,"reply":"Draft for Owner review:\n"+post,"done":state.get("done",[])+["marketing"]}

def owner_approval(state: dict) -> dict:
    decision=interrupt({"question":"Approve this demo member registration?","member":state["member"]})
    approved=str(decision).strip().lower() in ("yes","y","approve")
    log.info("owner approval decision=%s",approved)
    return {"approved":approved}

def operations(state: dict) -> dict:
    member=state["member"]
    save_member_request_csv(member)
    receipt=(f"GYMNEX AI — DEMO MEMBERSHIP REQUEST\n{member['name']} | {member['plan'].title()}\nFitness goal: {member['fitness_goal']}\nPlan amount: Rs {member['total']}")
    log.info("approved demo membership request saved")
    return {"invoice":receipt,"reply":"Owner approved the demo request.\n"+receipt+"\nNote: this example writes to CSV, not the live GYMNEX database.","done":state.get("done",[])+["operations"]}

def decline(state: dict) -> dict:
    log.info("member request declined")
    return {"reply":"The Owner did not approve this request. No demo member record was saved."}
