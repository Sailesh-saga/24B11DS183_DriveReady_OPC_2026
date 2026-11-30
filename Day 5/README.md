# Day 5 – Gym Management AI Agent: FAQ, RAG, Memory & Testing

## Overview
Day 5 extends the Gym Management AI Agent with a gym FAQ knowledge base, retrieval-augmented generation (RAG), conversation memory, and a simple test suite. The agent can answer questions about gym memberships, fees, opening hours, facilities, trainers, and common membership policies using stored FAQ information.

## Objectives
- Store gym FAQ information in a vector database.
- Retrieve relevant FAQ entries for a user's question.
- Use the retrieved information to help the LLM answer questions.
- Maintain conversation context using thread-based memory.
- Check memory isolation between separate conversation threads.
- Run test cases to evaluate agent responses.

## Technologies Used
- Python
- LangChain
- Groq LLM
- ChromaDB
- LangGraph checkpointer / `InMemorySaver`
- Google Colab

## Main Features
### 1. Gym FAQ Knowledge Base
A collection of sample gym FAQs is created for topics such as membership plans, prices, operating hours, personal training, facilities, registration, payments, renewals, cancellations, and general policies.

### 2. RAG with ChromaDB
FAQ documents are stored in a ChromaDB collection. When a user asks a question, the FAQ search tool retrieves relevant entries and provides them as context to the agent.

### 3. FAQ Search Tool
The `search_gym_faq` tool searches the FAQ collection and returns relevant results for the agent to use when answering.

### 4. Conversation Memory
The agent uses a checkpointer and thread IDs to retain conversation context within a conversation. Separate thread IDs are used to test whether information from one user conversation is kept separate from another.

### 5. Test Cases
The notebook runs test questions covering membership prices, opening hours, personal training fees, registration, and questions that require the agent to avoid guessing unsupported gym details.

## Example Questions
- What is the monthly membership fee?
- How much does the quarterly plan cost?
- Is the gym open on Sunday?
- How much does personal training cost?
- What membership plans are available?
- What did I tell you my name was?

## Sample Configuration
These values are examples used in the project and should be changed to match an actual gym:
- Monthly membership: ₹999
- Quarterly membership: ₹2,499
- Yearly membership: ₹7,999
- Personal training: ₹500 per session
- Monday–Saturday: 5 AM–10 PM
- Sunday: Closed

## How to Run
1. Open the Day 5 notebook in Google Colab.
2. Run the installation and import cells.
3. Add your Groq API key to Colab Secrets under the name `Groq` and enable notebook access.
4. Run the setup cells to initialize the LLM and FAQ database.
5. Run the FAQ/RAG, memory, and test cells in order.
6. Review the printed answers and test results.

> Do not place API keys directly in the notebook or commit them to GitHub.


## Notes
The FAQ content and membership prices are sample data. The test output depends on the LLM response and has not been guaranteed to pass in every run.
