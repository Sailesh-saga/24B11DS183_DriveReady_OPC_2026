import logging
import uuid
from langgraph.types import Command
from langgraph.errors import GraphRecursionError

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s",handlers=[logging.FileHandler("gymnex.log",encoding="utf-8"),logging.StreamHandler()])
from team import graph

print("GYMNEX AI Day 8 — type a gym question, 'Owner:' for a demo owner request, or 'quit'.")
while True:
    msg=input("\n> ").strip()
    if msg.lower()=="quit": break
    # CLI demo only: 'Owner:' is a convenience marker, not production authentication.
    caller_role="owner" if msg.lower().startswith("owner:") else "member"
    if caller_role=="owner": msg=msg.split(":",1)[1].strip()
    config={"configurable":{"thread_id":str(uuid.uuid4())},"recursion_limit":12}
    try:
        result=graph.invoke({"message":msg,"done":[],"caller_role":caller_role},config)
        if "__interrupt__" in result:
            m=result["__interrupt__"][0].value["member"]
            print(f"OWNER APPROVAL: {m['name']} | {m['plan']} | Rs {m['total']}")
            result=graph.invoke(Command(resume=input("Approve? yes / no: ").strip()),config)
        print("GYMNEX:",result.get("reply","Request completed."))
    except GraphRecursionError:
        print("GYMNEX: Workflow exceeded its step limit. No success should be assumed; inspect gymnex.log.")
    except Exception as exc:
        logging.getLogger("gymnex").exception("request failed")
        print(f"GYMNEX: Request failed ({type(exc).__name__}). Please retry or contact the administrator.")
