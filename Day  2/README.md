# Task 2: Stateful Multi-Turn Assistant Using OpenAI-Compatible Groq API

## 1. What the Task Is
The objective is to build a stateful, multi-turn gym management assistant using the standard `openai` Python SDK connected to Groq's OpenAI-compatible endpoint (`https://api.groq.com/openai/v1`). The assistant retains conversation context, uses structured membership data, logs helper function calls, handles API errors gracefully, and runs interactively in a console loop.


## 2. Systems & Setup Chosen
- **Use-Case / Domain System Selected:** Owner/front-desk assistant for **FitZone Gym**.
- **Execution Environment:** Google Colab (Python 3).
- **API & Model Setup:** Groq via the `openai` Python client (`base_url="https://api.groq.com/openai/v1"`) using `model="openai/gpt-oss-120b"` at `temperature=0.3`.
- **Authentication:** Existing Groq secret stored in Google Colab Secrets and loaded via `google.colab.userdata` (`Groq` secret name, as used in the original code).
- **Libraries Used:** `openai` (`OpenAI`, `RateLimitError`, `APIConnectionError`), `json`, and `functools`.

## 3. How It Was Implemented
1. **Connected OpenAI Client to Groq:** Initialized the `OpenAI` client with Colab `userdata.get("Groq")` and the Groq-compatible base URL.
2. **Structured Membership Data & JSON Handling:** Defined membership-plan fees (`monthly`: Rs 999, `quarterly`: Rs 2499, `yearly`: Rs 7999, `personal training`: Rs 500 per session), safe lookups with `.get()`, and JSON serialization/deserialization.
3. **Designed the Constrained System Prompt:** Injected plan fees into `SYSTEM` along with gym timings (Mon–Sat, 5 AM–10 PM), rules against inventing discounts or terms, fallback behavior, member memory instructions, and English/Telugu matching (under 50 words).
4. **Added a Logged Helper Function:** Built `get_fee(plan, sessions)` wrapped with a custom `@log_call` decorator (`functools.wraps`) to print arguments and results.
5. **Implemented Sliding-Window Memory & Error Handling:** Stored messages in `history` and restricted payload to the system prompt plus recent turns (`MAX_TURNS = 8`), catching `RateLimitError` and `APIConnectionError` with fallback replies.
6. **Built the Interactive Chat Loop:** Reads user queries via `input("You: ")`; exits when the user types `bye`, `exit`, or `quit`.

## 4. How to Run
1. Ensure your existing Groq API secret is available in Colab Secrets as `Groq` (same secret name as the source project) and enable Notebook access.
2. Open the Task 2 notebook/script in Google Colab and run cells sequentially.
3. Enter questions at the `You:` prompt and type `bye` to end the chat.
