# Task 8: Multi-Agent Supervisor Team & Human-in-the-Loop Approval in VS Code

## 1. Project Overview & Business Domain
- **Objective:** Upgrade Day 7 into a LangGraph supervisor team with specialist `sales` and `marketing` workers, an Owner approval interrupt, an `operations` worker, an `InMemorySaver` checkpointer, and file + console logging.
- **Selected Domain:** **GYMNEX AI — Your Intelligent Gym Business Manager**. The sales worker answers membership, timing and policy questions and collects membership requests. The marketing worker drafts Owner-requested gym promotions. Operations saves only Owner-approved demo member requests to `data/member_requests.csv`.
- **Execution Environment:** VS Code, Python 3.12, `.venv`, local CLI.
- **Important:** CSV is a demonstration adapter. It is not the live GYMNEX SQLAlchemy database. The `Owner:` CLI prefix is only a local demo shortcut and must never replace JWT/backend role verification in the real application.

## 2. Graph Architecture & Team Flow
```text
                 __start__
                     |
                     v
                 supervisor <----------------------------+
              /      |       \                           |
          sales   marketing  owner_approval                |
            |        |          /      \                  |
            |        |       yes        no                 |
            |        |        v          v                 |
            |        |   operations   decline               |
            |        |        |          |                  |
            +--------+--------+----------+------------------+
                     |
                   FINISH
                     v
                   __end__
```

## 3. Tech Stack & Configuration
| Component | Library / Service | Details |
| :--- | :--- | :--- |
| Graph Orchestration | `langgraph` | Supervisor-routed cyclic team graph with conditional edges and checkpointing |
| Specialist Agents | `langchain.agents.create_agent`, `@tool` | Sales agent uses plan, hours and FAQ tools; marketing drafts posts |
| Structured Outputs | `pydantic` | `MemberRequest`, `MemberRequestCheck` and supervisor `Decision` schemas |
| Demo Knowledge / Storage | Python dictionaries and CSV | Local plan/policy reference and approved demo requests |
| LLM & Logging | `langchain-groq`, `python-dotenv`, `logging` | Groq model from `.env`; routing log in `gymnex.log` |

## 4. Role Cards & Supervisor Routing
- **sales:** Answers FAQs, checks hours and plans, and gathers complete member request fields. It never saves records or reveals private member data.
- **marketing:** Drafts short promotional copy. The CLI labels `Owner:` messages as Owner for demonstration only; production must use authenticated JWT claims.
- **operations:** Runs only after explicit approval and saves one demo CSV row.
- **supervisor:** Uses deterministic completion guards before asking the LLM to route. A completed worker is not repeatedly invoked.
- **owner_approval:** Pauses with `interrupt()`; only explicit yes/approve resumes to operations.

## 5. Multi-Agent Sign-Off Tests
| Test Prompt | Expected Flow / Result |
| :--- | :--- |
| `What are your Sunday hours?` | `supervisor -> sales -> FINISH`; hours response, no approval |
| `What is the Annual Platinum plan price?` | `supervisor -> sales -> FINISH`; verified demo plan price |
| Complete membership request | `supervisor -> sales -> owner_approval`; yes saves one demo CSV row |
| Same request, Owner says no | `owner_approval -> decline`; CSV remains unchanged |
| `Owner: write a post about strength training` | `supervisor -> marketing -> FINISH`; draft only, no database write |
| Non-owner asks for marketing | Should not route to marketing; production must enforce role in backend |

## 6. Debugging & Break-It-on-Purpose Notes
1. Supervisor guards stop repeated sales/marketing execution and reduce LangGraph recursion loops.
2. `sales()` always returns its update dictionary, including when structured extraction fails.
3. Tool/LLM errors are not reported as successful registrations. The CLI reports failure and logs technical details without printing secrets.
4. Never use a user-supplied `Owner:` string as authentication in a deployed application.

## 7. Project Structure & How to Run
```text
Day 8/
├── tools.py       # ChatGroq, plans, hours, FAQ tools, demo CSV persistence
├── agents.py      # Sales, marketing, approval, operations and decline workers
├── team.py        # TeamState, supervisor, routing and checkpointer
├── app.py         # CLI runner and gymnex.log logging
└── README.md
```
1. Create and activate Python 3.12 venv.
2. `pip install -r requirements.txt`.
3. Add `GROQ_API_KEY=your_key` and optional `GROQ_MODEL=openai/gpt-oss-120b` to `.env`.
4. Run `python app.py`; test FAQs, membership requests, yes/no approval, and Owner marketing prompts.
