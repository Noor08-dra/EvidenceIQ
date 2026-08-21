# ScamShield

> **AI-Powered Fraud Investigation & Evidence Organizing Platform**

ScamShield is a web application designed to help victims of online fraud organize diverse digital evidence, reconstruct incident timelines, detect anomalies and suspicious patterns, and generate structured, police-ready fraud reports.

---

## The Problem

Victims of online fraud—such as phishing, investment scams, identity theft, unauthorized wire transfers, and crypto scams—often struggle to organize scattered digital evidence. Evidence is typically fragmented across chat exports, transaction receipts, screenshots, PDF bank statements, email threads, and text messages. 

When reporting fraud to law enforcement or financial institutions, victims face a confusing and overwhelming process, often presenting disorganized or incomplete records. **ScamShield** bridges this gap by providing an intuitive case-management platform that processes diverse digital artifacts, reconstructs chronological events, and structures reports for formal investigation.

---

## Technology Stack

### Frontend
- **Framework**: React 19 / Vite
- **Routing**: React Router v6
- **Styling**: Bootstrap 5 + Bootstrap Icons (No Tailwind CSS)
- **HTTP Client**: Axios

### Backend
- **Framework**: Python 3.11+ / FastAPI
- **Server**: Uvicorn
- **Validation & Serialization**: Pydantic v2
- **Environment Management**: python-dotenv / Pydantic Settings

### Database & Storage (Infrastructure)
- **Database**: PostgreSQL via Supabase
- **Authentication**: Supabase Auth
- **File Storage**: Supabase Storage

### AI & Analysis (Future Integration)
- **AI Core**: Anthropic Claude API (Claude 3.5 Sonnet / Claude 3 Opus)

---

## Project Structure

```
ScamShield/
├── frontend/                     # React + Vite frontend application
│   ├── public/                   # Static public assets
│   ├── src/
│   │   ├── components/           # Reusable UI components (Navbar, Footer, etc.)
│   │   ├── hooks/                # Custom React hooks (useAuth, etc.)
│   │   ├── layouts/              # Page layouts (MainLayout)
│   │   ├── pages/                # Application pages (Landing, Dashboard, Case, etc.)
│   │   ├── services/             # API client & services (api.js)
│   │   ├── utils/                # Utility helpers & formatters
│   │   ├── App.jsx               # App component & route definitions
│   │   ├── index.css             # Base styles and theme overrides
│   │   └── main.jsx              # Application entry point
│   ├── index.html                # Vite HTML template
│   ├── package.json              # Frontend dependencies and scripts
│   └── vite.config.js            # Vite configuration
│
├── backend/                      # FastAPI backend application
│   ├── app/
│   │   ├── api/                  # API routers (auth, cases, evidence, analysis, reports)
│   │   │   ├── router.py         # Root API router aggregator
│   │   │   ├── health.py         # System health endpoint
│   │   │   ├── auth.py           # Authentication routes
│   │   │   ├── cases.py          # Case management routes
│   │   │   ├── evidence.py       # Evidence handling routes
│   │   │   ├── analysis.py       # Fraud analysis trigger routes
│   │   │   └── reports.py        # Report generation routes
│   │   ├── models/               # Data model definitions
│   │   ├── schemas/              # Pydantic schemas for request/response validation
│   │   ├── services/             # Business logic & service layers (AI, timeline, etc.)
│   │   │   ├── ai_service.py     # Claude AI integration interface
│   │   │   ├── evidence_service.py # Evidence storage & ingestion
│   │   │   ├── timeline_service.py # Event chronological sequencing
│   │   │   ├── anomaly_service.py  # Anomaly & scam pattern detection
│   │   │   └── report_service.py   # Formal police report builder
│   │   ├── utils/                # Configuration and helper utilities
│   │   └── main.py               # FastAPI application initialization & middleware
│   └── requirements.txt          # Backend Python dependencies
│
├── supabase/                     # Supabase database & storage configs
│   ├── migrations/               # SQL migrations directory
│   └── seed.sql                  # Initial seed data placeholder
│
├── .env.example                  # Environment variable blueprint
├── .gitignore                    # Git ignore configuration
└── README.md                     # Project documentation
```

---

## Current Development Status

> [!NOTE]
> **Foundation Phase**: The current repository establishes the production-grade architectural foundation, modular routing, service boundaries, Pydantic schemas, and the 10 core responsive frontend pages. 
> 
> **Not Yet Implemented in this Step:**
> - Full Claude API integration & automated AI prompts
> - OCR & document parsing engines
> - Final PostgreSQL schema migrations
> - End-to-end vector embeddings / RAG pipelines
> - Live Supabase database synchronization

---

## Environment Variables

Copy `.env.example` to create your local `.env` configuration:

```bash
cp .env.example .env
```

| Variable | Description |
| :--- | :--- |
| `SUPABASE_URL` | Supabase project URL endpoint |
| `SUPABASE_ANON_KEY` | Supabase public anonymous API key |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase administrative service role key |
| `ANTHROPIC_API_KEY` | Anthropic Claude API key for future AI analysis |
| `PORT` | Backend server port (default: `8000`) |
| `HOST` | Backend bind host (default: `0.0.0.0`) |
| `VITE_API_BASE_URL` | Base API URL used by the React frontend |

---

## Getting Started

### Prerequisites
- **Node.js** (v18+ recommended) & **npm**
- **Python** (v3.10+ recommended) & **pip**

---

### Backend Setup & Execution

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create and activate a Python virtual environment:
   - **Windows**:
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. Install required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

4. Start the FastAPI development server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

5. Access interactive API documentation:
   - **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
   - **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
   - **Health Check**: [http://localhost:8000/api/health](http://localhost:8000/api/health)

---

### Frontend Setup & Execution

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install npm dependencies:
   ```bash
   npm install
   ```

3. Launch the Vite development server:
   ```bash
   npm run dev
   ```

4. Open the application in your browser:
   - [http://localhost:5173](http://localhost:5173)

---

## Core Application Routes

| Route | Page | Description |
| :--- | :--- | :--- |
| `/` | Landing | Public overview of ScamShield and platform capabilities |
| `/login` | Login | User authentication portal |
| `/signup` | Signup | Account registration portal |
| `/dashboard` | Dashboard | User case overview, summary metrics, and case registry |
| `/cases/new` | Create Case | Fraud case intake and incident details form |
| `/cases/:id` | Case Details | Case overview, status, and navigation to sub-modules |
| `/cases/:id/evidence` | Evidence Upload | File dropzone supporting screenshots, PDFs, chat exports |
| `/cases/:id/timeline` | Timeline | Chronological event sequence reconstructed from evidence |
| `/cases/:id/analysis` | Analysis Hub | AI-powered anomaly, relationship, and pattern detection hub |
| `/cases/:id/report` | Police Report | Formal structured fraud report ready for export |
