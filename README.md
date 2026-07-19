# Intelligent RCA Agent

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent-412991)
![LangChain](https://img.shields.io/badge/LangChain-Enabled-1C3C3C)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-Pytest-success)
![License](https://img.shields.io/badge/License-MIT-lightgrey)
![Status](https://img.shields.io/badge/Status-Interview--Ready-brightgreen)

Enterprise-grade **GenAI log analysis agent** for telecom orchestration platforms. Built for production-style incident response with **LangGraph multi-step reasoning**, **FastAPI integration**, and an optional **Streamlit demo UI**.

Designed to align with large-scale telco environments (Openet COG, Camel, Kafka EDR, VoltDB, Kubernetes observability).

## Resume Highlights

- Built an **LLM-powered RCA agent** integrated via REST API for log ingestion and structured incident output
- Implemented **LangGraph workflow**: preprocess → classify → runbook RAG → LLM analysis → structured report
- Supports **enterprise LLM gateway**, OpenAI-compatible APIs, and offline mock mode
- Returns **root cause, error summary, severity, confidence, evidence, and remediation actions**
- Includes **Docker**, **pytest**, sample telecom logs, and runbooks for demo/interview walkthrough

## Architecture

```text
Client / Kibana / Monitoring Webhook
        │
        ▼
FastAPI (/api/v1/analyze)
        │
        ▼
LangGraph RCA Pipeline
  1. preprocess_logs
  2. classify_incident
  3. retrieve_runbooks
  4. llm_root_cause_analysis
  5. generate_structured_report
        │
        ▼
Structured JSON RCA Report
```

## Tech Stack

- Python 3.11+
- FastAPI + Uvicorn
- LangGraph + LangChain
- Pydantic v2
- Streamlit UI
- Docker / Docker Compose
- Pytest

## Quick Start (Windows)

### 1. Setup

```powershell
git clone https://github.com/Mihir2808/intelligent-rca-agent.git
cd intelligent-rca-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install "pydantic==2.13.4" --only-binary=:all:
pip install -r requirements.txt
copy .env.example .env
```

Optional LangGraph stack:

```powershell
pip install -r requirements-agent.txt
```

Optional Streamlit UI:

```powershell
pip install -r requirements-ui.txt
```

### 2. Run API (mock mode works offline)

```powershell
git clone https://github.com/Mihir2808/intelligent-rca-agent.git
cd intelligent-rca-agent
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
```

Open docs: http://localhost:8080/docs

Quick health check:

```powershell
Invoke-RestMethod http://127.0.0.1:8080/api/v1/health
```

Run demo script:

```powershell
.\scripts\demo_api.ps1
```

### 3. Run Streamlit RCA Console (optional, separate terminal)

**Terminal 2** — API must already be running on port 8080:

```powershell
git clone https://github.com/Mihir2808/intelligent-rca-agent.git
cd intelligent-rca-agent
.\.venv\Scripts\Activate.ps1
pip install -r requirements-ui.txt
streamlit run ui/streamlit_app.py --server.port 8501 --server.address 127.0.0.1
```

Or:

```powershell
.\scripts\run_ui.bat
```

Open UI: http://localhost:8501

**UI features:**
- **Test Logs** — pick from 10 curated incident logs in `tests/logs/` (log1–log10)
- **Upload File** — analyze any `.log`, `.txt`, or `.json` from your device
- **Paste Logs** — paste raw log text directly
- **RCA dashboard** — severity, root cause, where to check, mitigation steps, evidence

**Test log API:**
- `GET /api/v1/test-logs`
- `GET /api/v1/test-logs/{log_id}` (e.g. `log1`, `log2`, … `log10`)

### 4. Run Tests

```powershell
git clone https://github.com/Mihir2808/intelligent-rca-agent.git
cd intelligent-rca-agent
.\.venv\Scripts\Activate.ps1
pytest -q
```

## Postman Collection

Import this file into Postman:

- `postman/Intelligent-RCA-Agent.postman_collection.json`

Set collection variable `baseUrl` to `http://localhost:8080`.

## Architecture PDF (Interview Handout)

- HTML: `docs/RCA_Agent_Architecture.html`
- PDF: `docs/RCA_Agent_Architecture.pdf`

## Master Interview Guide (Zero to Interview — Full PDF)

Complete end-to-end teaching document: architecture, tech stack definitions, under-the-hood flow, enterprise integration story, and 25+ interview Q&amp;A.

- **PDF:** `docs/RCA_Master_Interview_Guide.pdf`
- **HTML:** `docs/RCA_Master_Interview_Guide.html`
- **Regenerate PDF:** `.\scripts\generate_master_guide_pdf.ps1`

## API Usage

### Health

```http
GET /api/v1/health
```

### Analyze Logs

```http
POST /api/v1/analyze
Content-Type: application/json

{
  "logs": "...raw log text...",
  "service_name": "cog-provisioning-gateway",
  "environment": "production",
  "transaction_id": "TXN-884422991",
  "incident_context": "Alarm triggered for addSubscriber failure spike"
}
```

### Sample PowerShell Demo

```powershell
.\scripts\demo_api.ps1
```

## Response Fields

| Field | Description |
|-------|-------------|
| `incident_id` | Unique incident identifier |
| `severity` | CRITICAL / MAJOR / MINOR / WARNING / INFO |
| `category` | DATABASE / KAFKA / NETWORK / APPLICATION / etc. |
| `confidence_score` | 0-100 confidence |
| `executive_summary` | Leadership-ready summary |
| `error_summary` | Technical error overview |
| `root_cause` | Most likely root cause |
| `impact_assessment` | Business/technical impact |
| `evidence` | Supporting log evidence |
| `recommended_actions` | Prioritized remediation steps |
| `runbooks_used` | Matched operational runbooks |
| `agent_steps` | LangGraph pipeline trace |

## Enterprise LLM Configuration

### Enterprise gateway

```env
LLM_PROVIDER=gateway
GATEWAY_AI_URL=https://your-llm-gateway.example.com/api/v1/call_llm
GATEWAY_API_KEY=your-api-key
GATEWAY_CALLER_EMAIL=your.email@company.com
GATEWAY_VERIFY_SSL=false
LLM_MODEL=gpt-5.4
```

### OpenAI-compatible

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your-key
OPENAI_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
```

### Offline Demo / Tests

```env
LLM_PROVIDER=mock
```

## Project Structure

```text
intelligent-rca-agent/
├── app/
│   ├── agent/          # LangGraph workflow
│   ├── api/            # FastAPI routes
│   ├── llm/            # LLM gateway clients
│   ├── models/         # Pydantic schemas
│   ├── services/       # Business services
│   └── tools/          # Log parsing, runbooks, report parser
├── data/
│   ├── sample_logs/    # Telecom sample logs
│   └── runbooks/       # Operational runbooks for RAG
├── tests/
│   └── logs/           # log1–log10 curated demo incident logs
├── scripts/            # Demo scripts
├── Dockerfile
└── docker-compose.yml
```

## Docker

```powershell
docker compose up --build
```

- API: http://localhost:8080/docs
- UI: http://localhost:8501

## Integration in Enterprise Monitoring Stack

Recommended integration pattern:

1. Elasticsearch Watcher / alarm webhook calls `POST /api/v1/analyze`
2. Pass correlated logs + `transaction_id` + service metadata
3. Store JSON RCA output in Elasticsearch index `telecom-ai-rca-reports`
4. Link report from Kibana / UMS dashboard

## Security Notes

- Do **not** commit `.env` or API keys
- Set `API_KEY` in `.env` to protect endpoints in shared environments
- Scrub subscriber identifiers before sending logs to external LLMs

## Author

Built as an enterprise GenAI RCA agent for telecom orchestration log analysis and incident response automation.
