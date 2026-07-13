<div align="center">

# ⚡ Atlas AI

### Autonomous AI Agent Orchestration Platform

*Plan • Execute • Automate*

<br>

![Next.js](https://img.shields.io/badge/Frontend-Next.js_15-black?style=flat-square&logo=next.js)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791?style=flat-square&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)

</div>

---

## ✦ What is Atlas AI?

Atlas AI is an autonomous AI agent platform that transforms natural language goals into executable workflows.

It intelligently plans tasks, builds dependency graphs, executes independent steps concurrently, pauses for human approval before risky actions, and logs every decision in real time.

---

## ✦ Features

- 🤖 Autonomous AI Workflow Planning
- 📊 Dependency Graph (DAG) Execution
- ⚡ Parallel Task Scheduling
- 🛡 Human Approval System
- 🔄 Automatic Retry & Recovery
- 🐍 Sandboxed Python Execution
- 🌐 Web Search & API Tools
- 📡 Live WebSocket Execution Timeline
- 🧩 Visual Workflow Builder
- 🔐 JWT Authentication

---

## ✦ Tech Stack

| Layer | Technology |
|--------|------------|
| **Frontend** | Next.js 15 • React • TypeScript • Tailwind CSS |
| **Backend** | FastAPI • Python |
| **Database** | PostgreSQL • SQLAlchemy |
| **AI** | Groq • Llama 3 |
| **Realtime** | WebSockets |
| **Deployment** | Docker |

---

## ✦ Architecture

```text
                User Goal
                    │
                    ▼
             AI Workflow Planner
                    │
                    ▼
              Dependency Graph
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
 Parallel Task Runner     Approval System
        │                       │
        └───────────┬───────────┘
                    ▼
              Tool Execution
                    │
        Python • HTTP • Search • CSV
                    │
                    ▼
             Live Execution Feed
```

---

## ✦ Quick Start

```bash
git clone https://github.com/yourusername/atlas-ai.git
cd atlas-ai

cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local

docker compose up --build
```

Frontend → **http://localhost:3000**

Backend Docs → **http://localhost:8000/docs**

---

## ✦ Project Structure

```text
atlas-ai/
├── backend/
├── frontend/
├── docker-compose.yml
└── README.md
```

---

## ✦ Roadmap

- Knowledge Base (RAG)
- Task Queue (Celery + Redis)
- Tool Marketplace
- Scheduled & Webhook Triggers
- Monitoring Dashboard
- CI/CD Pipeline

---

## ✦ Authors

**Mesa Sarah Vasantha Zephyr**

---

<div align="center">

**Build autonomous workflows. Execute intelligently. Scale effortlessly.**

⭐ Star the repository if you found it useful!

</div>

---

## 📄 License

This project is licensed under the **MIT License**.
````
