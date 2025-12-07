# 🤖 AI Co-Pilot Report

> **Submitter:** Shreya Ravindra Gaikwad  
> **Project:** OneCard GenAI Assistant   
> **Date:** December 6, 2025

---

## 1. Summary of AI Usage
In accordance with the assignment guidelines, I utilized AI tools (Google Gemini & ChatGPT) to accelerate the development process. This allowed me to focus my time on **Product Logic**, **Architecture**, and **User Experience**, while delegating repetitive coding tasks to the AI.

**Ratio of Work:**
* **Architecture & Logic (Human):** 100%
* **Boilerplate Code (AI):** 50%
* **Debugging & Optimization (Hybrid):** 50/50

---

## 2. Tools & Applications

### A. Google Gemini 1.5 Flash (via API)
* **Role:** The "Brain" of the application.
* **Implementation:** I integrated Gemini to handle natural language understanding for policy questions.
* **Why:** Its low latency and free tier made it ideal for a student prototype without sacrificing response quality.

### B. ChatGPT / Large Language Models (Development Phase)
* **Role:** Coding Assistant & Scaffolder.
* **Specific Tasks:**
    1.  **Streamlit UI Generation:** I used prompts like *"Create a clean Streamlit chat interface with a sidebar and message history"* to generate the frontend code instantly.
    2.  **Regex Generation:** AI helped write the complex regular expressions used in the `process_query` function to extract payment amounts (e.g., finding "5000" in "Pay bill 5000").
    3.  **Library Resolution:** When `LangChain` had version conflicts, I used AI to identify the compatible version numbers for `requirements.txt`.

### C. Mermaid.js (Diagramming)
* **Role:** Visual Documentation.
* **Implementation:** I used AI to convert my architectural thoughts into `Mermaid.js` syntax, creating the system diagram found in the README.

---

## 3. Product Logic & Constraints (Human-Led)

While AI wrote the code, the **Product Logic** was strictly defined by me to ensure reliability:

* **The Hybrid Router:** I explicitly decided *not* to let the AI handle financial actions directly. I architected a deterministic "Router" that intercepts commands like "Block Card" and executes them via Python code. This prevents the LLM from "hallucinating" a secure action.
* **Session State:** I designed the `MockBankAPI` class to maintain state (decreasing balance after payment) to demonstrate a realistic customer journey, rather than static Q&A.

---

## 4. Conclusion
Using AI tools transformed this 1-day assignment from a coding sprint into a product design challenge. It enabled me to deliver a full-stack, voice-enabled prototype with robust documentation in under 24 hours.