# 🛍️ Shop Order AI Agent

A from-scratch AI agent built in Python using the **Groq API**. It simulates a shop assistant that checks inventory, drafts customer replies, and logs orders using the Think-Act-Observe loop.

## Features
- **Think-Act-Observe Loop:** Manually implemented in Python.
- **3 Custom Tools:** `check_stock`, `draft_reply`, `save_order`.
- **Step Limit:** Prevents infinite loops.
- **Human-in-the-Loop:** Requires terminal approval before saving an order.

## How to Run
1. Install dependencies: `pip install groq pandas`
2. Create a `.env` file with your `GROQ_API_KEY="your_key"` (or load it via environment).
3. Run: `python agent.py`
