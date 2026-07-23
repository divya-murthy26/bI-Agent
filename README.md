# Monday.com AI Business Intelligence Agent 🚀

A production-grade, full-stack AI Business Intelligence Agent that integrates dynamically with **monday.com GraphQL API** (Deals board and Work Orders board) to answer founder-level executive questions, disambiguate under-specified queries, audit raw data quality defects, and generate weekly executive briefings.

---

## 🏛️ System Architecture

```
                               ┌──────────────────────────────────────────┐
                               │           Next.js 14 Frontend            │
                               │   ChatGPT-style UI | Executive Briefing   │
                               └────────────────────┬─────────────────────┘
                                                    │ HTTP REST / JSON
                                                    ▼
                               ┌──────────────────────────────────────────┐
                               │          FastAPI Backend Engine          │
                               └──────┬─────────────┬─────────────┬───────┘
                                      │             │             │
                           ┌──────────┴─────┐  ┌────┴───────┐ ┌───┴──────────┐
                           │ Monday Client  │  │Data Cleaner│ │ Query Engine │
                           │ & Cache Engine │  │  (Pandas)  │ │ (Analytics)  │
                           └──────────┬─────┘  └────┬───────┘ └───┬──────────┘
                                      │             │             │
                                      └─────────────┼─────────────┘
                                                    ▼
                               ┌──────────────────────────────────────────┐
                               │   LLM Service & Insight Generator        │
                               │ (Ambiguity check + Executive Synthesis)  │
                               └──────────────────────────────────────────┘
```

---

## 📁 Repository Structure

```
monday-bi-agent/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py              # REST endpoints (/api/chat, /api/leadership-update, /api/boards/status)
│   │   ├── core/
│   │   │   └── config.py              # System settings & env var management
│   │   ├── models/
│   │   │   └── schemas.py             # Pydantic data schemas
│   │   └── services/
│   │       ├── cache.py               # In-memory TTL caching engine
│   │       ├── data_cleaner.py        # Pandas preprocessing & data quality auditor
│   │       ├── insight_generator.py   # Flow orchestrator (Fetch -> Clean -> Analyze -> Synthesize)
│   │       ├── leadership_update.py   # Weekly executive briefing generator
│   │       ├── llm_service.py         # OpenAI GPT integration & ambiguity handling
│   │       ├── monday_client.py       # Async Monday.com GraphQL API v2 client
│   │       └── query_engine.py        # Business metrics & cross-board alignment engine
│   ├── main.py                        # FastAPI application entrypoint
│   ├── requirements.txt               # Python dependencies
│   └── .env.example                   # Environment configuration template
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── globals.css            # Styling tokens & glassmorphism rules
│   │   │   ├── layout.tsx             # Root app layout
│   │   │   └── page.tsx               # Main Dashboard & Executive Chat container
│   │   └── components/
│   │       ├── ChatInterface.tsx      # Main message stream & input controller
│   │       ├── ChatMessage.tsx        # Markdown formatter & ambiguity choice buttons
│   │       ├── ConfigModal.tsx        # Settings & board credentials viewer
│   │       ├── DataQualityBanner.tsx  # Board health score & data defect disclosures
│   │       ├── LeadershipUpdateModal.tsx # Weekly Executive Briefing modal
│   │       ├── MetricCards.tsx        # Executive KPI summary cards
│   │       ├── Sidebar.tsx            # Navigation sidebar & controls
│   │       └── SuggestedQuestions.tsx # Quick-click starter query chips
│   ├── package.json                   # Frontend dependencies
│   ├── tailwind.config.js             # Tailwind styling configuration
│   ├── tsconfig.json                  # TypeScript compiler rules
│   └── .env.example                   # Frontend environment settings
│
├── DECISION_LOG.md                    # Two-page architecture & design decision document
└── README.md                          # Comprehensive project documentation
```

---

## 🔑 How to Configure Monday.com API Token

1. Log into your **monday.com** account.
2. Click your **profile avatar** (bottom-left) -> select **Administration** (or **Developer**).
3. Under **API**, copy your **Personal API Token** (GraphQL API v2).
4. Identify your **Board IDs**:
   - Open your **Deals** board in monday.com -> look at the browser URL: `https://yourcompany.monday.com/boards/1234567890`. Copy `1234567890`.
   - Open your **Work Orders** board -> copy its Board ID (e.g. `0987654321`).
5. Paste these values into `backend/.env`.

> 💡 **Demo Fallback Mode**: If no token or board IDs are supplied, the application automatically uses a realistic, messy mock dataset matching monday.com GraphQL structure out-of-the-box!

---

## ⚙️ Environment Variables

### Backend (`backend/.env`)
```env
MONDAY_API_TOKEN=your_monday_api_v2_token_here
MONDAY_DEALS_BOARD_ID=1234567890
MONDAY_WORK_ORDERS_BOARD_ID=0987654321

OPENAI_API_KEY=sk-your_openai_api_key_here
OPENAI_MODEL=gpt-4o

ENVIRONMENT=development
CACHE_TTL_SECONDS=300
```

### Frontend (`frontend/.env.local`)
```env
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

---

## 💻 Running Locally

### 1. Launch FastAPI Backend
```bash
cd backend
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Backend interactive docs: `http://localhost:8000/docs`

### 2. Launch Next.js Frontend
```bash
cd frontend
npm install
npm run dev
```
Frontend web interface: `http://localhost:3000`

---

## 🚀 Deployment Guide

### Deploying Frontend to Vercel
1. Push project repository to GitHub.
2. Import project on [Vercel](https://vercel.com).
3. Set **Root Directory** to `frontend`.
4. Add Environment Variable:
   - `NEXT_PUBLIC_BACKEND_URL`: `https://your-render-backend-url.onrender.com`
5. Click **Deploy**.

### Deploying Backend to Render
1. Create a new **Web Service** on [Render](https://render.com).
2. Connect your GitHub repository.
3. Set **Root Directory** to `backend`.
4. Set **Runtime** to `Python 3`.
5. Set **Build Command**: `pip install -r requirements.txt`
6. Set **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
7. Add Environment Variables (`MONDAY_API_TOKEN`, `MONDAY_DEALS_BOARD_ID`, `MONDAY_WORK_ORDERS_BOARD_ID`, `OPENAI_API_KEY`).
8. Click **Create Web Service**.
