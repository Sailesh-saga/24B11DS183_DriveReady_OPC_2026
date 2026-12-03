# Task 9: GYMNEX AI Telegram Assistant & Owner Approval Workflow

## 1. Project Overview & Business Domain
- **Objective:** Extend Day 8's multi-agent GYMNEX team to Telegram using `python-telegram-bot`, preserving LangGraph checkpoint/resume approval and sending the Owner Approve/Decline buttons.
- **Selected Domain:** **GYMNEX AI — Your Intelligent Gym Business Manager**. Telegram users can ask about gym hours, membership plans and policies. Complete demo membership requests are sent to the configured Owner for approval. Only approval resumes the graph and writes the demo CSV row.
- **Important:** This is an integration exercise, not a production connection to the real GYMNEX database. CSV is used as demo storage. The Telegram Owner is identified by configured numeric `OWNER_CHAT_ID`; do not trust a text prefix as authentication.

## 2. Telegram & Graph Workflow
```text
Telegram member / Owner
          |
          v
       bot.py
          |
          v
   LangGraph supervisor
      /          \
   sales       marketing (verified Owner only)
      |
 complete membership request
      |
      v
 owner_approval interrupt
      |
      +---- Owner Approve / Decline buttons
      |                |
      |             callback
      |                |
   yes / no <----------+
      |
  operations / decline
      |
  CSV demo record only after approval
      |
  reply sent to original Telegram user
```

## 3. Configuration
Create a local `.env` file (never commit it):
```env
GROQ_API_KEY=your_groq_key
GROQ_MODEL=openai/gpt-oss-120b
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
OWNER_CHAT_ID=your_numeric_telegram_chat_id
```
`OWNER_CHAT_ID` is the numeric Telegram ID of the person allowed to approve requests. Keep tokens and keys private.

## 4. Implementation Summary
1. `tools.py` provides Groq, demo membership plan details, gym hours, FAQs and approved CSV persistence.
2. `agents.py` defines the sales, marketing, Owner approval, operations and decline workers.
3. `team.py` supervises the workers, applies deterministic completion guards and compiles the checkpointed graph.
4. `bot.py` provides `/start`, `/menu`, `/myid`, message handling and Owner inline approval buttons. The graph runs in a worker thread so it does not block Telegram's event loop.
5. Each request receives a unique `thread_id`; the exact thread is resumed when the Owner clicks a button.

## 5. Verification & Edge Cases
| Test | Expected Outcome |
| :--- | :--- |
| `/start`, `/menu`, `/myid` | Returns welcome, demo plan list and chat ID |
| Ask Sunday hours | Answers from configured gym hours |
| Ask another person's private information | Does not disclose private member data |
| Complete member request | Owner receives Approve / Decline buttons; member is told it is pending |
| Owner approves | One demo CSV record is saved and member receives confirmation |
| Owner declines | No record is saved; member receives decline response |
| Non-owner presses approval button | Callback is rejected |
| Missing `OWNER_CHAT_ID` | Request is not saved; configuration issue is reported |
| Invalid/missing Telegram token | Bot stops with a clear configuration error |
| Graph recursion / LLM failure | No success is claimed; error is reported |

## 6. Repository Structure
```text
Day 9/
├── tools.py         # Groq, plans, FAQ tools and demo CSV storage
├── agents.py        # Specialist workers and approval operations
├── team.py          # Supervisor graph and checkpointing
├── bot.py           # Telegram commands, messages and approval callbacks
├── requirements.txt
└── README.md
```

## 7. How to Run
1. Create/activate Python 3.12 virtual environment.
2. `pip install -r requirements.txt`.
3. Add the four `.env` values above.
4. Start with `python bot.py`.
5. In Telegram, send `/start`, ask a plan question, then test a membership request and Owner approval.

**Production integration note:** For the real GYMNEX app, replace `save_member_request_csv()` with a service-layer call to the SQLAlchemy database. Use authenticated backend role claims and database permission checks. Do not create a second independent database or treat this bot's in-memory `pending` dictionary as durable production state.
