# Task 1: Constrained LLM Assistant & Prompt Guard

## Overview
This task covers two parts using the Groq API:
1. **Constrained Domain Assistant:** Built with `langchain_groq` (`ChatGroq`, model `openai/gpt-oss-120b`, `temperature=0`) acting as the front-desk assistant for **FitZone Gym** under strict gym facts, rules, and a 60-word limit.
2. **Prompt Injection Detection:** Uses the `groq` SDK with `meta-llama/llama-prompt-guard-2-22m` to test whether an input attempts to override system instructions.

## Setup & API Key
- Install packages: `pip install langchain_groq groq`
- Add your existing Groq secret in Google Colab **Secrets** as `Groq` or `GROQ_API_KEY` (enable **Notebook access**). The script fetches it via `google.colab.userdata` and sets `os.environ["GROQ_API_KEY"]`.

## What the Code Does
- **System Prompt (`FitZone Gym`):** Sets gym hours (Mon–Sat, 5 AM–10 PM), membership options, blocks invented discounts or trainer availability, and enforces responses under 60 words.
- **`ask(question)` & Test Queries:** Sends system and human messages to `llm.invoke(...)` and tests membership costs, Sunday availability, enrollment, and workout-plan requests.
- **Prompt Guard Check:** Sends a prompt-injection test string to `meta-llama/llama-prompt-guard-2-22m` and prints the result.
