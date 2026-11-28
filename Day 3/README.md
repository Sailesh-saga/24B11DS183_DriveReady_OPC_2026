# Task 3: LangChain Assistant, Evaluation Suite & Agent Preview

## 1. What the Task Is & System Chosen
- **Goal:** Build a stateful conversational assistant in LangChain (`ChatPromptTemplate`, `MessagesPlaceholder`, `StrOutputParser`) using Groq (`openai/gpt-oss-20b`), test it against a custom CSV benchmark, run prompt and temperature experiments, and preview a LangChain agent (`create_agent`).
- **Selected Business System:** **FitZone Gym** membership, schedule, and owner-help assistant.
- **Environment:** Google Colab (Python 3) with the existing Groq secret loaded from Colab Secrets.


## 2. Core Implementation & Outputs (Cells 1–4)
1. **Setup (`Cell 1`):** Installed `langchain` and `langchain-groq`, configured the Groq secret, and initialized `ChatGroq(model="openai/gpt-oss-20b", temperature=0.3)`.
2. **Conversational Chain with Memory (`Cell 2`):** Built the LCEL pipeline `prompt | llm | StrOutputParser()` using `MessagesPlaceholder("history")` and `ask(question)`.
   - The assistant is instructed to retain the member's name and conversational context and answer using the gym's known policies, fees, and opening hours.
3. **Automated Test Runner (`Cell 3`):** Implemented `run_tests("tests.csv")` to check whether each model reply contains the expected `must_include` keyword.
4. **LangChain Agent Sneak Peek (`Cell 4`):** Initialized `create_agent(model=llm, tools=[], system_prompt=SYSTEM)` and verified the empty-tool agent preview.


## 3. Hands-On Work & Test Design
1. **Custom Business Adaptation:** Rewrote `SYSTEM` for FitZone Gym with plan fees (monthly Rs 999, quarterly Rs 2499, yearly Rs 7999, personal training Rs 500/session), hours, rules, and a fallback response.
2. **10-Question Test Suite:** Embedded tests cover plan costs, hours, Sunday closure, joining rules, multi-session training fee arithmetic, unknown plans, unsafe medical advice, and Telugu queries.
3. **Prompt Refinement:** The prompt explicitly instructs the model to state exact fees and timings from facts; this helps reduce omissions.
4. **Temperature Experiment:** Higher temperature can cause varied wording and may reduce exact-keyword test passes across runs.
5. **Architecture Classification:**
   - Membership fee multiplication: **Plain code** (deterministic arithmetic).
   - One question about gym hours or fees: **One LLM call**.
   - Checking member records, confirming trainer availability, logging enrollment, and notifying a member: **Agent workflow** when connected to the required tools.

## 4. How to Run
1. Add the existing Groq secret in Colab Secrets as `Groq` and enable Notebook access.
2. Run the Task 3 script/notebook cells in order. If using the CSV test runner, create `tests.csv` before running `run_tests()`.
