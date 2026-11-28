# Task 4: Tool-Using LangChain Agent, Pydantic Validation & Google Sheets Integration

## 1. What the Task Is & System Chosen
- **Goal:** Upgrade the conversational assistant into a LangChain Agent (`create_agent`) equipped with custom `@tool` functions, Pydantic input validation (`BaseModel` & `with_structured_output`), Google Sheets persistence via `gspread`, execution trace inspection (`pretty_print()`), and tool-routing experiments.
- **Selected Business System:** **FitZone Gym** membership, schedule, member-enrollment, and fee-lookup assistant for an owner/front-desk workflow.
- **Environment & Setup:** Google Colab using `langchain`, `langchain-groq` (`ChatGroq`, `openai/gpt-oss-20b`, `temperature=0.2`), `pydantic`, `gspread`, the existing Groq secret in Colab Secrets, and Google Colab OAuth.

## 2. Core Implementation & Outputs (Cells 1–4)
1. **Setup & Google Sheet Initialization (`Cell 1`):** Installs dependencies, initializes `ChatGroq`, authenticates Google, and creates the **`FitZone Memberships`** sheet with columns `name`, `plan`, `sessions`, `start_date`, `needs_trainer`, `total`.
2. **Pydantic Model & Custom Tools (`Cell 2`):** Defines `Membership` schema with allowed plans (`monthly`, `quarterly`, `yearly`), positive session count, start date, and trainer-interest flag. Includes tools:
   - `get_fee(plan, sessions)`: calculates plan/training fees or reports unlisted plans.
   - `is_open(day)`: gym hours (5 AM–10 PM Mon–Sat; Sunday closed).
   - `log_membership(...)`: validates details, calculates total, and appends confirmed membership rows to Google Sheets.
3. **Stateful Agent Execution (`Cell 3`):** Creates `agent = create_agent(model=llm, tools=[get_fee, is_open, log_membership], system_prompt=SYSTEM)` with message history retention.
4. **Trace Inspection & Edge-Case Testing (`Cell 4`):** Inspects `HumanMessage` -> `AIMessage` tool calls -> `ToolMessage` -> final answer and tests missing dates, unknown plans, and zero sessions.

## 3. Hands-On Work & Observations
1. **Custom `@tool` Functions:** Implements typed, documented tools for fee lookup, gym opening hours, and enrollment logging.
2. **Structured Extraction (`with_structured_output`):** Tests extracting enrollment details from natural-language messages into validated `Membership` objects.
3. **Google Sheets Persistence:** Logs enrollment only after required member details are provided and validated.
4. **Tool Docstring Sensitivity:** Includes a temporary poorly-described tool example to demonstrate how metadata affects tool selection; the normal agent is restored afterward.
5. **Execution Trace Count (`pretty_print()`):** Counts model/tool message steps for a sample query.
6. **Owner-Assistant Use Cases:** This starter handles membership/enrollment, fees, opening hours, and trainer interest. More gym-owner operational capabilities (attendance insights, renewals, payment follow-up) can be added as separate tools when real data sources are available.

## 4. How to Run
1. Use your existing Groq secret in Colab Secrets as `Groq` and enable Notebook access.
2. Run Cell 1 and complete Google OAuth. On later runs, replace the sheet creation line with `gc.open("FitZone Memberships")` if you want to use the existing sheet.
3. Run remaining cells in sequence and check the Google Sheet URL for logged rows.
