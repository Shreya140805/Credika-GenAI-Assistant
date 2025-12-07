# 💳 OneCard GenAI Assistant

> **Product Manager Intern Assignment | FPL Technologies**
> A hybrid AI assistant that combines **RAG (Retrieval-Augmented Generation)** for policy inquiries with **Deterministic Actions** for banking tasks.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-red)
![LangChain](https://img.shields.io/badge/Orchestration-LangChain-green)
![Gemini](https://img.shields.io/badge/LLM-Gemini%201.5%20Flash-orange)

---

## 📖 Project Overview

This project simulates a next-generation customer support bot for a credit card platform. It addresses the core challenge of financial AI: **balancing flexibility with security.**

Unlike standard chatbots that rely solely on LLMs (which can hallucinate), this system features a **Hybrid Router Architecture**:

1.  **Information Retrieval (RAG):** Uses a Vector Database to answer static questions (e.g., *"What are the late fees?"*) based on policy documents.
2.  **Action Execution (API):** Uses a deterministic router to trigger Python functions for secure tasks (e.g., *"Block my card"*), ensuring 100% accuracy for financial operations.

### 🎯 Key Capabilities
* **Platform Agnostic:** Built on Streamlit to be accessible via any Web or Mobile browser.
* **Stateful Memory:** The simulated Core Banking System remembers your balance updates and transactions across the conversation.
* **Context Aware:** Intelligently switches between "Help Desk Mode" (RAG) and "Banking Mode" (API).
* **Developer Mode:** Includes a sidebar toggle to visualize the routing logic in real-time.

---

## 🏗️ Architecture

The system follows a modular **"Brain-Tool-Memory"** architecture:

![Architecture Diagram](assets/architecture.png)
*(Note: System Diagram available in `assets/` folder)*

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend** | Streamlit | Lightweight, responsive UI for Chat & Voice interaction. |
| **Router** | Python Logic | **The Guardrail.** Directs traffic to ensure LLMs never handle sensitive transaction logic directly. |
| **Info Agent** | LangChain + FAISS | **RAG System.** Searches `knowledge_base.txt` to answer policy questions without hallucinations. |
| **Action Agent** | Python Class | **Mock API.** Simulates a backend with persistent session state (Balance, Transactions). |
| **LLM** | Google Gemini 1.5 | Synthesizes natural language answers from the RAG context. |

---

## 🛠️ Installation & Setup

Follow these steps to run the prototype locally.

### 1. Clone the Repository
Start by cloning the repository to your local machine:
```bash
git clone [https://github.com/YOUR_USERNAME/credit-card-bot.git](https://github.com/YOUR_USERNAME/credit-card-bot.git)
cd credit-card-bot
```
### 2. Install Dependencies
Next, install the required Python libraries using pip:
```bash
pip install -r requirements.txt
```
### 3. Configure Enviroment
Create a .env file in the root directory and add your API key:
```bash
GOOGLE_API_KEY=your_actual_api_key_here
```

### 4. Run the Application
Finally, start the Streamlit server:
```bash
streamlit run app.py
```

🧠 Design Decisions ("Product Logic")
1. Why a Hybrid Router instead of pure Agents? Financial applications require zero tolerance for error in transactional tasks.

The Risk: Asking an LLM to "block a card" probabilistically might result in a polite success message without the actual backend code ever running.

The Solution: I implemented a Rule-Based Intent Router. High-stakes keywords (Pay, Block, Balance) trigger hard-coded Python functions. Only ambiguous or informational queries are sent to the LLM. This ensures security and reliability.

2. Why Local Embeddings? I used HuggingFace (all-MiniLM-L6-v2) for local embeddings instead of an API call for every search.

Benefit: Reduces latency and removes dependency on external embedding APIs, making the search component faster and cheaper to scale.

## 📂 Project Structure

```text
credit-card-bot/
├── app.py                  # MAIN: Application Logic (Streamlit + LangChain)
├── knowledge_base.txt      # DATA: Source of Truth for RAG (Policies, Fees)
├── requirements.txt        # SETUP: Python Dependencies
├── .env                    # SECURITY: API Keys (Not tracked by Git)
├── assets/
│   └── architecture.png    # DELIVERABLE: System Design Diagram
└── ai_copilot_report.md    # DELIVERABLE: Summary of AI tools used
```
---
🤖 ***AI Co-Pilot Report***

In accordance with assignment guidelines, I utilized AI tools to accelerate development:

***Code Scaffolding***: Used to generate the boilerplate Streamlit UI and CSS.

***Debugging***: Assisted in resolving library version conflicts (LangChain vs. Core).

***Full Report***: Read the detailed AI Co-Pilot Report here

---





