# OctaSense AI - Multi-Agent EDA & Decision Copilot

**Bristol Myers Squibb**

An end-to-end data science analysis tool powered by **8 specialized Claude AI agents** running in a 5-stage parallel pipeline. Agents automatically profile, explore, detect anomalies, engineer features, recommend models, interpret business impact, and generate a comprehensive report for any dataset you upload.

**Upload a CSV. Get a full data science analysis in minutes. No code required.**

---

## How It Works

```
 Upload Dataset (CSV/Excel)
        |
        v
 +-------------------------------+
 |   8 AI Agents in 5 Stages    |   All agents use Claude Sonnet 4
 |   with parallel execution    |
 +-------------------------------+
        |
        v
 Full Analysis Report + Interactive Charts + Python Code + Excel Download
        |
        v
 Chat with your results (ask follow-up questions)
```

### The 8-Agent Pipeline (5-Stage Parallel Architecture)

```
Stage 1:  [Profiler]
               |
Stage 2:  [EDA] + [Insights] + [Anomaly]    <-- parallel
               |
Stage 3:  [Feature Eng] + [Model Rec]       <-- parallel
               |
Stage 4:  [Business Interpreter]
               |
Stage 5:  [Report Generator]                <-- compiles pre-built sections
```

| # | Agent | What it does | Output |
|---|-------|-------------|--------|
| **1** | Data Profiler | Schema, types, missing values, stats, target detection | Data quality report |
| **2** | EDA | Auto-generates interactive Plotly charts | Histograms, scatter plots, heatmaps, boxplots, violin plots |
| **3** | Insights | Discovers non-obvious patterns, correlations, segments | Data-backed insights with numbers |
| **4** | Anomaly Detection | Finds outliers, data quality red flags, impossible values | Anomaly report + visualizations |
| **5** | Feature Engineer | Suggests transformations with copy-paste Python code | Code snippets for preprocessing |
| **6** | Model Recommender | Recommends 3-5 ML models with complete starter code | Ranked models + runnable Python |
| **7** | Business Interpreter | Translates findings into executive-friendly language | Key findings, KPIs, action items |
| **8** | Report Generator | Compiles incrementally-built sections into a final report | Full analysis report |

All 8 agents use **Claude Sonnet 4** (`claude_model_fast` and `claude_model_quality` both point to the same Sonnet model). Each agent auto-generates its report section on completion. The report generator compiles these pre-built sections, making Stage 5 fast.

---

## Quick Start

### Prerequisites

- **Python 3.10+** with pip
- **Node.js 18+** with npm
- **AWS credentials** configured at `~/.aws/credentials` (for Claude via Bedrock)

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```

> **Important:** Do NOT use `--reload` flag. It kills pipeline threads on file changes.

### 2. Frontend

```bash
cd frontend
npm install --legacy-peer-deps
npm run dev
```

### 3. Use It

1. Open **http://localhost:5173** in your browser
2. Upload a CSV file or select one of the 4 bundled sample datasets
3. Click **Start Analysis**
4. Watch 8 agents analyze your data in real-time with streaming reasoning
5. Browse results, interactive charts, and the live findings dashboard
6. Chat with your results after 4+ agents complete (floating chat panel)
7. Download the Excel report with 7 sheets

---

## Bundled Datasets

| Dataset | Rows | Columns | Type | Domain |
|---------|------|---------|------|--------|
| Titanic | 891 | 12 | Binary Classification | Classic ML |
| Customer Churn | 5,000 | 13 | Binary Classification | Telecom |
| Pharma Drug Performance | 500 | 16 | EDA / Time Series | Pharma (12 drugs, revenue/prescriptions/market share) |
| Pharma Patient Outcomes | 500 | 15 | EDA / Outcomes | Pharma (8 drugs, adherence/adverse events/NPS/cost) |

All 4 datasets have **pre-computed profiles** in `datasets/cache/` with cached domain hints and profiler summaries. These serve as fallbacks if the profiler agent fails and provide domain context to downstream agents.

---

## Architecture

```
Frontend (React + Vite + Tailwind + Plotly.js + Zustand)
         |
         | REST + SSE (real-time streaming)
         v
Backend (FastAPI + Uvicorn)
  |-- API Layer (/api/upload, /api/pipeline, /api/stream, /api/chat)
  |-- Orchestrator (5-stage parallel pipeline runner)
  |-- 8 Claude Agents (all Sonnet 4)
  |-- Python Tools (pandas, sklearn, plotly, openpyxl)
  |-- SSE Event Bus (thread-safe, streams reasoning to frontend)
  |-- Excel Report Generator (7-sheet .xlsx export)
  +-- In-Memory Session Store
```

### Tech Stack

| Layer | Technologies |
|-------|-------------|
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, Zustand, react-plotly.js, Lucide icons |
| **Backend** | FastAPI, Uvicorn, SSE-Starlette, Pydantic, openpyxl |
| **AI** | Claude Sonnet 4 (via AWS Bedrock), tool-use agentic loop |
| **Data/ML** | pandas, numpy, scikit-learn, plotly |
| **Theme** | BMS light theme -- white base, BMS purple (#BE2BBB) primary accent, premium CSS animations |

---

## Key Features

### Parallel Pipeline Execution
Stages 2 and 3 run agents in parallel using `asyncio.gather`, cutting total pipeline time significantly compared to sequential execution.

### BMS Light Theme with Premium Animations
Professional light theme using Bristol Myers Squibb brand colors. Premium CSS animations include Stripe-style animated gradient background, staggered reveals for pipeline steps, breathing borders on upload dropzone, card lift hover effects, hero title shimmer, and glow pulse on running agents.

### Incremental Report Building
Each agent auto-generates its report section as it completes via `_build_section_from_results()`. The Report Generator (Stage 5) compiles these pre-built sections rather than regenerating from scratch.

### Live Findings Dashboard
The `LayerSummary` component displays stats cards and key metrics as agents finish, giving real-time visibility into analysis progress.

### Smart Auto-Switch
The UI automatically navigates to the latest running agent but does not steal focus when the user is reviewing completed results.

### Chat with Results
After 4+ agents complete, a floating `ChatPanel` appears. Users can ask follow-up questions about their data and the AI responds using all accumulated pipeline results as context.

### Excel Report Download
A single-click download generates a `.xlsx` file with 7 sheets covering all analysis dimensions (overview, EDA, insights, anomalies, features, models, business interpretation).

### Cached Profiler Fallback
Pre-computed profiles in `datasets/cache/` provide guaranteed data context even if the profiler agent fails or produces poor output.

### Rate Limit Handling
Exponential backoff retry (up to 6 retries, starting at 15s) for Bedrock rate limits. Tool output truncation at 1,500 characters. Max 8 agent turns per agent.

---

## Project Structure

```
DataScienceAgent-EDA+Models/
|
+-- datasets/                    # 4 bundled sample datasets
|   +-- titanic.csv, customer_churn.csv
|   +-- pharma_drug_performance.csv, pharma_patient_outcomes.csv
|   +-- cache/                   # Pre-computed profiles + domain hints
|
+-- docs/                        # Technical documentation
|   +-- technical-documentation.md
|   +-- rate-limit-learnings.md
|
+-- backend/
|   +-- requirements.txt         # Python dependencies
|   +-- app/
|       +-- main.py              # FastAPI app with CORS + lifespan
|       +-- config.py            # Settings (model IDs, paths, limits)
|       +-- api/                 # REST + SSE endpoints
|       |   +-- router.py        # Route registration
|       |   +-- upload.py        # POST /api/upload
|       |   +-- datasets.py      # GET /api/datasets, POST /api/datasets/{name}/load
|       |   +-- pipeline.py      # POST /api/pipeline/start, GET status, GET report
|       |   +-- steps.py         # GET /api/pipeline/results/{session}/{step}
|       |   +-- sse.py           # GET /api/stream/{session_id}
|       |   +-- chat.py          # POST /api/chat (conversational Q&A)
|       +-- agents/              # 8 specialized Claude agents
|       |   +-- base.py          # BaseAgent - agentic tool-use loop with retry
|       |   +-- profiler.py, eda.py, insights.py, anomaly_detector.py
|       |   +-- feature_engineer.py, model_recommender.py
|       |   +-- business_interpreter.py, reporter.py
|       +-- tools/               # Python functions agents can call
|       |   +-- data_tools.py, viz_tools.py, stats_tools.py
|       |   +-- feature_tools.py, ml_tools.py, tuning_tools.py, report_tools.py
|       |   +-- excel_report.py  # Excel .xlsx report generation (7 sheets)
|       +-- orchestrator/        # Pipeline execution
|       |   +-- pipeline.py      # 5-stage parallel pipeline runner
|       |   +-- event_bus.py     # Thread-safe SSE event pub/sub
|       +-- models/              # Pydantic schemas
|       |   +-- schemas.py, session.py
|       +-- storage/
|           +-- session_store.py # In-memory session dictionary
|
+-- frontend/
    +-- package.json
    +-- vite.config.ts           # Vite config with /api proxy to :8000
    +-- tailwind.config.js       # BMS brand colors + typography
    +-- src/
        +-- App.tsx              # Routes + ErrorBoundary
        +-- main.tsx             # React entry point
        +-- index.css            # BMS theme, premium animations, scrollbar
        +-- api/
        |   +-- client.ts        # Axios API client
        |   +-- sse.ts           # EventSource SSE connection with retry
        +-- store/
        |   +-- pipelineStore.ts # Zustand global state
        +-- types/
        |   +-- index.ts         # TypeScript types + PIPELINE_STEPS
        +-- hooks/
        |   +-- useSSE.ts, usePipeline.ts
        +-- components/
            +-- layout/          # Header, Sidebar, MainLayout
            +-- upload/          # UploadPage (drag-drop + sample datasets)
            +-- pipeline/        # PipelineView, StepCard, AgentThinking,
            |                      ChatPanel, LayerSummary
            +-- results/         # 8 result components (one per agent)
            +-- shared/          # PlotlyChart, DataTable, StatusBadge, CopyButton
```

---

## API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| `POST` | `/api/upload` | Upload CSV/Excel file, returns session_id |
| `GET` | `/api/datasets` | List 4 bundled sample datasets |
| `POST` | `/api/datasets/{filename}/load` | Load a sample dataset |
| `POST` | `/api/pipeline/start` | Start the 8-agent pipeline |
| `GET` | `/api/pipeline/status/{session_id}` | Get pipeline progress |
| `GET` | `/api/pipeline/results/{session_id}/{step}` | Get results for a specific step |
| `GET` | `/api/pipeline/report/{session_id}` | Download Excel report (.xlsx, 7 sheets) |
| `GET` | `/api/stream/{session_id}` | SSE stream for real-time agent reasoning |
| `POST` | `/api/chat` | Chat with pipeline results (requires session_id + message) |

### SSE Events

| Event | Data | When |
|-------|------|------|
| `reasoning` | `{agent, text}` | Agent is thinking/analyzing |
| `tool_result` | `{agent, tool, output}` | Tool execution completed |
| `step_started` | `{step}` | Agent step begins |
| `step_complete` | `{step}` | Agent step finished with results |
| `step_error` | `{step, error}` | Agent step failed |
| `pipeline_complete` | `{session_id}` | All 8 agents finished |

---

## Configuration

All settings are in `backend/app/config.py`:

| Setting | Default | Description |
|---------|---------|-------------|
| `aws_region` | `us-east-1` | AWS Bedrock region |
| `claude_model_fast` | `us.anthropic.claude-sonnet-4-20250514-v1:0` | Sonnet 4 (all agents) |
| `claude_model_quality` | `us.anthropic.claude-sonnet-4-20250514-v1:0` | Sonnet 4 (all agents) |
| `max_agent_turns` | `8` | Max tool-use iterations per agent |
| `max_upload_size_mb` | `50` | Max file upload size |

No `.env` file needed -- uses AWS Bedrock via `~/.aws/credentials`.

---

## Key Design Decisions

1. **No model training in UI** -- Too slow for a demo. Agents provide complete, copy-paste Python code instead.
2. **In-memory sessions** -- No database needed for a demo. Sessions are lost on restart.
3. **Thread-safe event bus** -- Pipeline runs in a separate thread; `queue.Queue` bridges to async SSE.
4. **Plotly JSON transport** -- Charts created server-side as Plotly figures, serialized to JSON, rendered interactively on frontend with react-plotly.js.
5. **Parallel pipeline** -- Stages 2 and 3 run agents concurrently via `asyncio.gather`, cutting total runtime.
6. **Unified model** -- All agents on Sonnet 4 (config supports fast/quality split if needed).
7. **Incremental report** -- Each agent builds its own report section; the reporter just compiles them.
8. **BMS light theme** -- White base, BMS purple primary accent, premium Stripe-style animations.
9. **Cached profiler fallback** -- Pre-computed profiles guarantee downstream agents always have data context.
10. **Rate limit resilience** -- Exponential backoff, tool output truncation, and conservative turn limits prevent Bedrock throttling.

---

## Debugging Tips

- **Pipeline runs in a separate thread** with its own event loop (see `api/pipeline.py`)
- **Do NOT use `uvicorn --reload`** -- file changes trigger reloads that kill running pipeline threads
- **In-memory sessions lost on restart** -- user must re-upload/re-load dataset
- **Each agent takes 10-30s** depending on dataset size and number of tool calls
- **Full pipeline runtime: 2-4 minutes** per dataset (faster than sequential due to parallelism)
- **Check `backend/agent_errors.log`** for agent-specific errors with full tracebacks
- **SSE connection** auto-reconnects with exponential backoff (max 5 retries)
- **Rate limits** -- if Bedrock throttles, agents retry with exponential backoff (15s, 30s, 60s...)
- **Profiler fallback** -- if profiler output is poor (< 100 chars or starts with "I'll"), the orchestrator auto-generates a summary or uses `datasets/cache/` fallback
- **Tool output truncation** -- tool results are capped at 1,500 characters to stay within token budgets
- **Inter-stage delays** -- 2-second pauses between pipeline stages to avoid Bedrock rate limit bursts

---

## Development

### Adding a New Agent

1. Create `backend/app/agents/my_agent.py` inheriting from `BaseAgent`
2. Implement: `name`, `system_prompt`, `get_tools()`, `get_tool_handlers()`, `build_user_message()`
3. Override `model` property to select fast or quality model
4. Override `max_tokens` property if needed (default 2048)
5. Add the agent to the appropriate stage in `backend/app/orchestrator/pipeline.py`
6. Add a result component in `frontend/src/components/results/MyResults.tsx`
7. Register the component in `frontend/src/components/pipeline/StepCard.tsx` RESULT_COMPONENTS
8. Add the step to `PIPELINE_STEPS` in `frontend/src/types/index.ts`

### Adding a New Tool

1. Add the function to the appropriate tool module in `backend/app/tools/`
2. Function signature: `async def my_tool(input_data: dict, context: dict, results: dict) -> str`
3. Add the tool definition to the agent's `get_tools()` return list
4. Add the handler mapping to `get_tool_handlers()`

---

## License

Built for a 2-day Claude Code workshop demo at Bristol Myers Squibb.
