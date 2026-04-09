# OctaSense AI -- Multi-Agent EDA & Decision Copilot

## Project Overview
An end-to-end EDA & Data Science insights tool with a React + FastAPI UI powered by 8 specialized Claude agents in a 5-stage parallel architecture. Upload a dataset and the agents automatically analyze it (EDA Layer) then tell you what to do about it (Decision Copilot).

**Focus:** EDA, insights, suggestions, and code -- NOT model training (too slow for UI).
**Built for:** 2-day Claude Code workshop demo (Bristol Myers Squibb)
**Author:** Data Scientist (Pharma domain)
**Status:** Complete -- All features implemented, BMS light theme, premium animations, chat, Excel export

---

## What's Been Done (DO NOT REDO)

### Day 1 -- Full Stack Built
- Complete FastAPI backend with 8 agents, 7 tool modules, SSE streaming
- Complete React frontend with 19+ components, Zustand store, SSE hooks
- 4 bundled datasets (titanic, customer_churn, pharma_drug_performance, pharma_patient_outcomes)
- AWS Bedrock integration working
- Pipeline runs in separate thread with thread-safe event bus
- End-to-end tested: Profiler + EDA + Insights agents confirmed working

### Day 2 -- Agent Tuning + Quality
- [x] All 8 agent system prompts rewritten -- structured execution plans, quality standards, output format specs
- [x] Model selection -- All agents on Sonnet 4 (claude_model_fast and claude_model_quality both point to Sonnet)
- [x] Per-agent max_tokens -- 2048 default (business/report 3000)
- [x] Max agent turns reduced to 8 -- prevents runaway tool loops
- [x] Tool output truncation (1500 chars) -- keeps token budgets manageable
- [x] Rate limit handling -- exponential backoff retry (6 retries, starting at 15s)
- [x] Richer context passing -- insights agent gets column lists + investigation suggestions, business interpreter sees result counts, reporter gets accumulated sections

### Day 2 -- Parallel Pipeline
- [x] 5-stage parallel pipeline -- Profiler -> [EDA+Insights+Anomaly parallel] -> [Feature+Model parallel] -> Business -> Report
- [x] Incremental report building -- each agent auto-generates its report section as it completes; reporter just compiles
- [x] Sleep gaps between stages -- 2s pauses to avoid Bedrock rate limit bursts
- [x] Cached profiler fallback -- `datasets/cache/` has pre-computed profiles; auto-generated summary if agent produces poor output

### Day 2 -- New Features
- [x] Chat feature -- POST /api/chat endpoint + floating ChatPanel component, appears after 4+ agents complete
- [x] Excel report download -- GET /api/pipeline/report/{session_id} generates .xlsx with 7 sheets via openpyxl
- [x] Live findings dashboard -- LayerSummary component shows stats cards as agents finish
- [x] Smart auto-switch -- navigates to latest running agent but does not steal view when reviewing completed results
- [x] CopyButton component -- reusable copy-to-clipboard for code snippets
- [x] Pre-computed dataset context -- 4 sample datasets have cached profiles and domain hints in datasets/cache/
- [x] Pharma datasets -- Drug Performance (500 rows, 16 cols, 12 drugs) + Patient Outcomes (500 rows, 15 cols, 8 drugs)

### Day 2 -- BMS Light Theme + Premium Animations
- [x] Renamed app to **OctaSense AI** (Bristol Myers Squibb)
- [x] BMS brand light theme -- white base, BMS purple (#BE2BBB) primary, aqua/mint accents
- [x] BMS Trebuchet MS font family throughout
- [x] Premium CSS animations -- Stripe-style gradient background, staggered reveals, breathing borders, card lift, hero shimmer, glow pulse
- [x] Skeleton shimmer loading, fade-in animations, pulsing status dots
- [x] BMS accent bar (purple/aqua/mint gradient) on cards

### Day 2 -- Bug Fixes
- [x] CRITICAL: EDA profiler context key -- EDA agent was looking for `"profiler"` instead of `"data_profiler"` in results
- [x] 5 unprotected tool handlers -- Added try-except to feature_engineer and model_recommender tools
- [x] Insights schema missing required field -- compute_correlation_pairs tool was missing `"required": []`
- [x] Sidebar global variable -- Replaced mutable module-level `globalStepIndex` with pre-computed `STEP_NUMBERS` record
- [x] .gitignore -- Added debug.log, uvicorn.log, *.log, .claude/

---

## Architecture

```
React (Vite + Tailwind + Plotly.js + Zustand)
        |
        | REST + SSE (real-time streaming)
        v
FastAPI Backend
  |-- Orchestrator (5-stage parallel pipeline)
  |     Stage 1: Profiler
  |     Stage 2: EDA + Insights + Anomaly  (parallel)
  |     Stage 3: Feature Eng + Model Rec   (parallel)
  |     Stage 4: Business Interpreter
  |     Stage 5: Report Generator (compiles pre-built sections)
  |-- 8 Claude Agents (all Sonnet 4)
  |-- Python Tools Layer (pandas, sklearn, plotly, openpyxl)
  |-- SSE Event Bus (streams reasoning + results to frontend)
  |-- Chat Endpoint (Q&A over pipeline results)
  +-- Excel Report Generator (7-sheet .xlsx export)
```

## Tech Stack
- **Frontend:** React 18 + TypeScript + Vite + Tailwind CSS + Zustand + react-plotly.js
- **Backend:** FastAPI + Uvicorn + SSE-Starlette + openpyxl
- **AI:** Claude Sonnet 4 (all agents) via AWS Bedrock
- **Data/ML:** pandas, numpy, scikit-learn, plotly
- **State:** In-memory session store (dict-based)
- **UI Theme:** BMS light theme (white base, BMS purple #BE2BBB primary accent, aqua/mint supporting)

---

## The 8 Agents Pipeline (5-Stage Parallel Architecture)

### Stage 1 -- Profiler (sequential, must be first)
| # | Agent | Output |
|---|-------|--------|
| 1 | **Data Profiler** | Stats + data quality report |

### Stage 2 -- EDA Layer (parallel): "What is happening?"
| # | Agent | Output |
|---|-------|--------|
| 2 | **EDA** | Interactive Plotly charts |
| 3 | **Insights** | Data-backed insights with numbers |
| 4 | **Anomaly Detection** | Anomalies + charts |

### Stage 3 -- Decision Copilot (parallel): "What should we do?"
| # | Agent | Output |
|---|-------|--------|
| 5 | **Feature Engineer** | Suggestions + code snippets |
| 6 | **Model Recommender** | Ranked models + starter code |

### Stage 4 -- Business Interpretation
| # | Agent | Output |
|---|-------|--------|
| 7 | **Business Interpreter** | Executive summary + action items |

### Stage 5 -- Report Compilation
| # | Agent | Output |
|---|-------|--------|
| 8 | **Report Generator** | Comprehensive report (compiles pre-built sections) |

All agents auto-run -- no user intervention needed during the pipeline.

---

## Folder Structure

```
DataScienceAgent-EDA+Models/
+-- CLAUDE.md                    <-- This file (project context)
+-- .gitignore
+-- datasets/                    <-- 4 bundled sample datasets
|   +-- titanic.csv, customer_churn.csv
|   +-- pharma_drug_performance.csv  <-- 500 rows, 16 cols, 12 drugs
|   +-- pharma_patient_outcomes.csv  <-- 500 rows, 15 cols, 8 drugs
|   +-- cache/                   <-- Pre-computed profiles + domain hints
+-- docs/
|   +-- technical-documentation.md
|   +-- rate-limit-learnings.md
+-- backend/
|   +-- requirements.txt
|   +-- app/
|       +-- main.py              <-- FastAPI app entry point
|       +-- config.py            <-- Settings (model IDs, paths, limits)
|       +-- api/                 <-- REST + SSE endpoints
|       |   +-- router.py, upload.py, datasets.py, pipeline.py, steps.py, sse.py
|       |   +-- chat.py          <-- POST /api/chat (conversational Q&A)
|       +-- models/              <-- Pydantic schemas + session state
|       |   +-- schemas.py, session.py
|       +-- agents/              <-- BaseAgent + 8 specialized agents
|       |   +-- base.py, profiler.py, eda.py, insights.py,
|       |   |   anomaly_detector.py, feature_engineer.py,
|       |   |   model_recommender.py, business_interpreter.py, reporter.py
|       +-- tools/               <-- Python functions Claude agents call
|       |   +-- data_tools.py, viz_tools.py, stats_tools.py,
|       |   |   feature_tools.py, ml_tools.py, tuning_tools.py, report_tools.py
|       |   +-- excel_report.py  <-- Excel .xlsx report generation (7 sheets)
|       +-- orchestrator/        <-- Pipeline runner + event bus
|       |   +-- pipeline.py, event_bus.py
|       +-- storage/             <-- In-memory session store
|           +-- session_store.py
+-- frontend/
    +-- package.json, vite.config.ts, tailwind.config.js
    +-- src/
        +-- App.tsx, main.tsx, index.css
        +-- api/                 <-- client.ts, sse.ts
        +-- store/               <-- pipelineStore.ts (Zustand)
        +-- types/               <-- index.ts
        +-- hooks/               <-- useSSE.ts, usePipeline.ts
        +-- components/
            +-- layout/          <-- Header, Sidebar, MainLayout
            +-- upload/          <-- UploadPage, DataPreview
            +-- pipeline/        <-- PipelineView, StepCard, AgentThinking,
            |                       ChatPanel, LayerSummary
            +-- results/         <-- ProfileResults, EDAResults, FeatureResults,
            |                       RecommendResults, ReportResults, etc.
            +-- shared/          <-- PlotlyChart, DataTable, StatusBadge, CopyButton
```

---

## Key Design Patterns

### BaseAgent Tool-Use Loop
Every agent inherits `BaseAgent` which runs a Claude API agentic loop:
1. Send system prompt + user message + tools to Claude
2. Response: pipe reasoning text to SSE
3. If Claude calls tools: execute Python handlers (truncate output to 1500 chars) -> return results -> loop
4. If Claude stops: extract summary -> emit step_complete
5. Max 8 iterations safety limit
6. Rate limit: exponential backoff retry (6 retries, 15s initial backoff)

### Incremental Report Building
Each agent's results are converted to a markdown section via `_build_section_from_results()` in the orchestrator. The reporter receives all accumulated sections in `context["results"]["_accumulated_report_sections"]` and compiles them into the final report.

### Visualization Flow
Agent calls chart tool -> Plotly figure created -> `fig.to_json()` -> stored in results -> SSE to frontend -> react-plotly.js renders interactive chart

### Code Suggestions Flow
Feature Engineer + Model Recommender agents analyze the data -> generate Python code snippets -> stored in results -> frontend renders code blocks with CopyButton

### Chat Flow
After 4+ agents complete -> ChatPanel appears -> user sends message via POST /api/chat -> backend builds context from all pipeline results -> Claude responds using accumulated analysis context

---

## API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/api/upload` | Upload CSV/Excel file |
| GET | `/api/datasets` | List bundled sample datasets |
| POST | `/api/datasets/{filename}/load` | Load a sample dataset |
| POST | `/api/pipeline/start` | Start the 8-agent pipeline |
| GET | `/api/pipeline/status/{session_id}` | Get pipeline progress |
| GET | `/api/pipeline/results/{session_id}/{step}` | Get step results |
| GET | `/api/pipeline/report/{session_id}` | Download Excel report (.xlsx) |
| GET | `/api/stream/{session_id}` | SSE stream for real-time updates |
| POST | `/api/chat` | Chat with pipeline results (session_id + message) |

---

## Running the Project

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```
No `.env` file needed -- uses AWS Bedrock via `~/.aws/credentials` automatically.
**Note:** Do NOT use `--reload` flag -- it kills pipeline threads on file changes.

### Frontend
```bash
cd frontend
npm install --legacy-peer-deps
npm run dev   # Starts on http://localhost:5173
```

---

## Dependencies

**Backend:** fastapi, uvicorn, sse-starlette, anthropic, pandas, numpy, scikit-learn, plotly, openpyxl, python-multipart, pydantic-settings

**Frontend:** react, react-dom, react-router-dom, zustand, react-plotly.js, plotly.js, axios, react-dropzone, react-markdown, lucide-react, tailwindcss

---

## Configuration
- **AI Provider:** AWS Bedrock (no API key needed -- uses ~/.aws/credentials)
- **Model (Sonnet 4):** `us.anthropic.claude-sonnet-4-20250514-v1:0` -- all 8 agents (both claude_model_fast and claude_model_quality point to Sonnet)
- **Region:** us-east-1
- **Max agent turns:** 8 (per agent)
- **Per-agent max_tokens:** 2048 default, 3000 for business interpreter and reporter
- **Tool output truncation:** 1500 characters max
- **Rate limit retry:** 6 retries with exponential backoff starting at 15 seconds

## Key Debugging Notes
- Pipeline runs agents in a **separate thread** with its own event loop (see `api/pipeline.py`)
- Event bus uses **thread-safe `queue.Queue`** (not asyncio.Queue) to bridge pipeline thread -> SSE subscribers
- Do NOT use `uvicorn --reload` -- file changes trigger reloads that kill running pipeline threads
- In-memory sessions are lost on server restart -- user must load dataset again
- **Parallel stages** -- Stages 2 and 3 use `asyncio.gather`; if one agent fails, others in the same stage continue
- **Sleep gaps** -- 2-second pauses between stages prevent Bedrock rate limit bursts
- **Profiler fallback** -- if profiler output is poor (< 100 chars or starts with "I'll"), orchestrator auto-generates summary from DataFrame or uses `datasets/cache/` cached profile
- **Agent errors** logged to `backend/agent_errors.log` with full tracebacks
- **Tool output truncation** -- tool results capped at 1500 chars to stay within token budgets
- **Chat endpoint** -- uses Sonnet model, builds context from all pipeline results, maintains per-session conversation history

## Notes
- Charts are transported as Plotly JSON specs, rendered interactively on frontend
- No database -- all state is in-memory (sufficient for demo)
- Feature Engineer and Model Recommender are SUGGESTION-ONLY with code output
- No model training in the UI -- too slow/tedious; provide starter code instead
- Two pharma datasets included: Drug Performance (12 drugs, revenue/prescriptions/market share) and Patient Outcomes (8 drugs, adherence/adverse events/NPS/cost)
- PlotlyChart is lazy-loaded to avoid blocking initial page render
- Error boundary wraps the app to show meaningful error messages instead of white screen
- Each agent takes ~10-30s depending on dataset size and tool calls
- Full pipeline: ~2-4 minutes (faster than sequential due to Stage 2/3 parallelism)
- Excel report generates 7 sheets covering all analysis dimensions
- Chat feature available after 4+ agents complete
- LayerSummary shows live stats cards as agents finish
- Smart auto-switch: UI navigates to running agent but does not steal focus from completed results being reviewed
