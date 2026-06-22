# 🛍️ AI Shopping Assistant — Multi-Agent LangChain Architecture

An intelligent shopping assistant built with a **Multi-Agent** architecture using LangChain and FastAPI.  
Instead of a single model trying to handle everything, each domain has its own specialized agent — and a Router Agent decides who handles what.

---

## 🏗️ Architecture

```
User Request
      ↓
 Router Agent
      ↓  (picks the right tool)
 Sub-Agent  ──►  Product Agent
             ──►  Order Agent
             ──►  Customer Agent
             ──►  Payment Agent
             ──►  Shipping Agent
      ↓  (calls a tool)
   Tool  (search_product / get_order_status / apply_coupon / ...)
      ↓  (HTTP request)
 FastAPI Backend  (60 endpoints, loaded from api_registry.xlsx)
      ↓
  Response
```

The Router Agent analyzes the user's message and routes it to the correct Sub-Agent.  
Each Sub-Agent is responsible for one domain and uses its own set of tools.  
Every tool makes an HTTP call to the FastAPI backend and returns the result.

---

## ✨ Features

- **Multi-Agent routing** — 1 router + 5 specialized sub-agents
- **60 API endpoints** — dynamically loaded from an Excel registry
- **LangGraph recursion guard** — prevents infinite loops with small local models
- **Currency middleware** — automatically appends `TMN` to all price fields
- **Chat UI** — simple HTML/JS frontend that talks to the `/chat` endpoint
- **Fully local** — runs with [LM Studio](https://lmstudio.ai/), no OpenAI key needed

---

![Chat UI](screenshot.png)

## 🗂️ Project Structure

```
P02/
├── agents/
│   ├── router_agent.py       # Routes requests to the right sub-agent
│   ├── product_agent.py
│   ├── order_agent.py
│   ├── customer_agent.py
│   ├── payment_agent.py
│   └── shipping_agent.py
│
├── tools/
│   ├── product_tools.py      # search, filter, recommend, stock check
│   ├── order_tools.py        # create, status, cancel, track, cart, return
│   ├── customer_tools.py     # profile, addresses, purchase history
│   ├── payment_tools.py      # pay, refund, coupon, invoice
│   ├── shipping_tools.py     # methods, cost, track, estimate
│   └── all_tools.py          # single import point for all tools
│
├── backend/
│   ├── main.py               # FastAPI app with all 60 endpoints
│   ├── fake_database.py      # In-memory mock data
│   ├── registry_loader.py    # Loads API registry from Excel
│   └── api_registry.xlsx     # 60 API definitions (name, method, url, description)
│
└── index.html                # Chat UI
```

---

## 🚀 Getting Started

### 1. Install dependencies

```bash
pip install fastapi uvicorn langchain langchain-openai langgraph pandas openpyxl requests
```

### 2. Start LM Studio

- Download [LM Studio](https://lmstudio.ai/)
- Load a model that supports tool calling (recommended: **Qwen 2.5 7B Instruct**)
- Start the local server on port `1234`

### 3. Start the backend

```bash
cd P02
uvicorn backend.main:app --reload
```

### 4. Open the chat UI

Open `index.html` in your browser, click **Connect**, and start chatting.

---

## 💬 Example Queries

```
I want to buy the Asus laptop, my customer ID is 1, place the order
What is the status of order 1001?
Apply coupon OFF10 to order 1001
How much does express shipping take?
Show me products under 5,000,000 Toman
What is in my cart? my customer ID is 1
I want to return order 1002, the product was damaged
```

---

## 🔑 Key Technical Decisions

| Problem | Solution |
|---|---|
| Small local model getting stuck in infinite loops | Added `recursion_limit` + `GraphRecursionError` handler |
| Tools calling wrong API endpoints (422 errors) | Synced all tool URLs with actual FastAPI routes |
| Model picking wrong agent for unrelated queries | Added detailed `system_prompt` to every agent |
| Currency unit being guessed randomly (VND, $, etc.) | Added `"All prices are in Iranian Tomans"` to router prompt |
| Persian keyword search returning empty results | Changed search to word-by-word AND matching |
| Project working in Farsi but model thinking in English | Refactored all docstrings, prompts, and API docs to English |

---

## 🛠️ Tech Stack

- **LangChain** — agent framework
- **LangGraph** — agent execution engine (via `create_agent`)
- **FastAPI** — mock backend
- **LM Studio** — local LLM server
- **Qwen 2.5 7B Instruct** — recommended model for tool calling

---

## 📌 Notes

- This project uses a **mock in-memory database** (`fake_database.py`) — data resets on every server restart
- The backend has no authentication — for demo/academic purposes only

---

## 👤 Author

Fardin Amirtaheri
