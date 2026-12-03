from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field, EmailStr
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
from tools import llm, PLANS, save_member_request_csv

class MemberRequest(BaseModel):
    """Validated membership request extracted from a prospective member's message."""
    name: str = Field(description="Member's full name", min_length=2)
    email: EmailStr = Field(description="Member's email address")
    phone: str = Field(description="Member's contact number")
    plan: Literal["monthly essential", "quarterly pro", "half-yearly elite", "annual platinum"]
    fitness_goal: Literal["weight loss", "muscle gain", "general fitness", "strength", "endurance"]

class GymState(TypedDict, total=False):
    message: str
    member: dict
    approved: bool
    reply: str

extractor = llm.with_structured_output(MemberRequest)

def receptionist(state: GymState) -> dict:
    member = extractor.invoke(state["message"])
    data = member.model_dump()
    data["plan"] = data["plan"].lower()
    data["total"] = PLANS[data["plan"]]["price"]
    return {"member": data}

def owner_approval(state: GymState) -> dict:
    decision = interrupt({"question": "Approve this demo member registration request?", "member": state["member"]})
    return {"approved": str(decision).strip().lower() in ("yes", "y", "approve")}

def operations(state: GymState) -> dict:
    member=state["member"]
    # Side effects happen only after the approval interrupt has resumed successfully.
    save_member_request_csv(member)
    return {"reply": f"Owner-approved demo request saved for {member['name']}. Plan: {member['plan'].title()} | Amount: Rs {member['total']}. This CSV exercise is not a live GYMNEX database registration."}

def decline(state: GymState) -> dict:
    return {"reply": "The request was not approved. No member request was saved."}

def after_approval(state: GymState) -> str:
    return "operations" if state.get("approved") else "decline"

builder=StateGraph(GymState)
for name,fn in [("receptionist",receptionist),("owner_approval",owner_approval),("operations",operations),("decline",decline)]:
    builder.add_node(name,fn)
builder.add_edge(START,"receptionist")
builder.add_edge("receptionist","owner_approval")
builder.add_conditional_edges("owner_approval",after_approval,{"operations":"operations","decline":"decline"})
builder.add_edge("operations",END)
builder.add_edge("decline",END)
graph=builder.compile(checkpointer=InMemorySaver())
