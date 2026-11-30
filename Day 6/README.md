# Day 6 – Gym Management AI Agent: Intent Classification & LangGraph Workflow

## Overview
Day 6 builds on the Gym Management AI Agent by organizing its behavior into a workflow using LangGraph. The agent classifies the user's message and routes it to the appropriate handler: membership-related requests, gym FAQ questions, or other/general messages.

## Objectives
- Define a shared state for the workflow.
- Classify user messages into intents.
- Create separate handlers for membership requests, FAQ questions, and general messages.
- Route requests through a LangGraph state graph.
- Visualize the workflow and test normal and tricky user messages.

## Technologies Used
- Python
- LangChain
- LangGraph
- Groq LLM
- Pydantic structured output
- ChromaDB FAQ retrieval (from the previous task)
- Google Colab

## Workflow
1. **User Input** – receives a message from the user.
2. **Intent Classification** – classifies the message as `membership`, `faq`, or `other`.
3. **Routing** – sends the message to the corresponding node.
4. **Membership Handler** – responds to membership registration/renewal and plan-related requests, using available tools where needed.
5. **FAQ Handler** – retrieves gym FAQ information and answers questions about prices, hours, facilities, and policies.
6. **Other Handler** – handles greetings and requests outside the supported gym-agent tasks.
7. **Output** – returns the response to the user.

## Intent Categories
- **membership:** registration, renewals, membership plans, fees, or membership-related actions.
- **faq:** questions about gym hours, prices, facilities, trainers, policies, or gym information.
- **other:** greetings or requests that do not fit the supported categories.

## Main Components
### GymState
A typed state structure stores the user's message, detected intent, and reply as the workflow moves through nodes.

### Intent Schema
A Pydantic model defines the allowed intent values and helps the classifier return structured information.

### Classifier
The classifier uses the LLM with structured output to determine the user's intent.

### Agent Nodes
Separate nodes handle FAQ questions, membership requests, and other messages. The FAQ handler uses FAQ retrieval and gym information tools. The membership handler uses the membership-related tools available in the notebook.

### Conditional Routing
LangGraph conditional edges route the state based on the classified intent.

### Graph Visualization
The notebook renders the workflow graph so the routing structure can be inspected visually.

## Example Inputs
- What is the monthly gym membership price?
- I'm Sailesh. Register me for two monthly memberships starting on 30 November. I want a trainer.
- Good morning!
- How much does the yearly membership cost?
- Can I get two monthly memberships starting tomorrow?
- Monthly membership ki entha cost avutundi and Sunday open untunda?

## How to Run
1. Open the Day 6 notebook in Google Colab.
2. Run the installation and import cells.
3. Add your Groq API key to Colab Secrets under the name `Groq` and enable notebook access.
4. Run the LLM setup and gym configuration cells.
5. Run the classifier, handler, and graph-building cells in sequence.
6. Display the graph visualization.
7. Run the normal and tricky test messages and inspect the responses.

> Never share your API key or commit it to the repository.


## Notes
This is a learning/demo agent using sample gym information. It does not confirm real payments, membership activation, or actual trainer availability unless connected to and verified by a real gym system. The code has not been independently executed in this environment, so runtime success and test results are not guaranteed.
