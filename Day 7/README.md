# Task 7: Human-in-the-Loop Approval Graph & Local VS Code Setup in LangGraph

## 1. Project Overview & Business Domain
- **Objective:** Build a four-node LangGraph (`StateGraph`) workflow with `InMemorySaver` checkpointing, Pydantic structured extraction, and a human-in-the-loop (`interrupt()`) Owner approval gate before saving a membership request.
- **Selected Domain:** **GYMNEX AI — Your Intelligent Gym Business Manager**. The workflow extracts prospective member details, validates an official demo membership plan and fitness goal, pauses for Owner approval (`yes` / `no`), and records approved demo requests in `data/member_requests.csv`.
- **Execution Environment:** Visual Studio Code, Python 3.12, `.venv` virtual environment, local terminal CLI.
- **Important:** This is a standalone learning exercise following the supplied reference project's pattern. The CSV file is a demo store; it does not write to the live GYMNEX SQLAlchemy database.

## 2. Graph Architecture & Approval Flow
```text
                 __start__
                     |
                     v
               receptionist
          (extract + validate member)
                     |
                     v
               owner_approval
                  interrupt
                /          \
          approved          declined
             v                 v
        operations          decline
      (save demo CSV)     (no write)
             \                 /
                   __end__
```

## 3. Tech Stack & Configuration
| Component | Library / Service | Details |
| :--- | :--- | :--- |
| Graph Orchestration | `langgraph` (`StateGraph`, `START`, `END`) | Four-node typed workflow with conditional routing and `Command(resume=...)` |
| Checkpointing | `InMemorySaver` | Keeps the interrupted request available for Owner decision |
| Structured Extraction | `pydantic` + `llm.with_structured_output(MemberRequest)` | Validates name, email, phone, plan and fitness goal |
| LLM & Environment | `langchain-groq`, `python-dotenv` | Reads `GROQ_API_KEY` and `GROQ_MODEL` from `.env` |
| Demo Storage | Python `csv`, `pathlib` | Appends only approved demo requests to `data/member_requests.csv` |

## 4. State Schema, Role Split & Approval Nodes
- **`receptionist`:** Extracts member details and calculates the plan amount from the local `PLANS` reference dictionary. It does not save data.
- **`owner_approval`:** Pauses using `interrupt()` and accepts explicit `yes`, `y`, or `approve` decisions.
- **`operations`:** Writes the request to CSV only after approval has resumed.
- **`decline`:** Returns a rejection message and leaves the CSV unchanged.
- **`MemberRequest`:** Requires full name, valid email, phone, one of four official plan labels, and one of five fitness goals.

## 5. Approval Flow & Validation Tests
| Input / Action | Owner Decision | Expected Flow / Outcome |
| :--- | :---: | :--- |
| Complete member request with Monthly Essential | yes | `receptionist -> owner_approval -> operations`; one demo CSV row |
| Complete member request | no | `receptionist -> owner_approval -> decline`; no CSV write |
| Unknown plan | Not reached | Pydantic validation rejects the request |
| Missing email or phone | Not reached | Structured extraction/validation fails; no CSV write |

## 6. Hands-On Work & Observations
1. The extraction node and persistence node are separate so unapproved requests cannot be saved.
2. The CSV write is deliberately placed after `interrupt()` in `operations`, not before it. LangGraph may replay the interrupted node when resumed, so side effects must not happen before the interrupt.
3. This exercise uses sample plan data. In the full GYMNEX application, retrieve plans and member records from the database and enforce role permissions in backend services.

## 7. How to Run
1. Open `Day 7` in VS Code and create/activate an environment: `py -3.12 -m venv .venv` then ` .venv\Scripts\Activate.ps1`.
2. Install: `pip install -r requirements.txt`.
3. Create `.env` with `GROQ_API_KEY=your_key` and optionally `GROQ_MODEL=openai/gpt-oss-120b`.
4. Run `python app.py` and test both `yes` and `no` decisions.
