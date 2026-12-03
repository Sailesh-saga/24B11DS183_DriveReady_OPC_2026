import uuid
from langgraph.types import Command
from graph import graph

print("GYMNEX AI - Day 7: Owner approval for a demo member request")
while True:
    msg=input("\nProspective member message (or 'quit'): ").strip()
    if msg.lower()=="quit": break
    config={"configurable":{"thread_id":str(uuid.uuid4())}}
    try:
        result=graph.invoke({"message":msg},config)
        if "__interrupt__" in result:
            member=result["__interrupt__"][0].value["member"]
            print(f"OWNER APPROVAL: {member['name']} | {member['plan']} | Rs {member['total']} | {member['fitness_goal']}")
            answer=input("Approve? yes / no: ").strip()
            result=graph.invoke(Command(resume=answer),config)
        print("GYMNEX:",result.get("reply","Request completed."))
    except Exception as exc:
        print("GYMNEX: Could not process this request. Check required fields, API configuration and logs.")
        print("Technical detail:",type(exc).__name__,str(exc))
