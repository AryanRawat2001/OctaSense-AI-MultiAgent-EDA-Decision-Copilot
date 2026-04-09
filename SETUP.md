# OctaSense AI — Setup Guide

## Prerequisites
- Python 3.10+ 
- Node.js 18+
- AWS credentials configured at ~/.aws/credentials (for Claude via Bedrock)

## Backend Setup
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```
Note: Do NOT use --reload flag — it kills pipeline threads.

## Frontend Setup
```bash
cd frontend
npm install --legacy-peer-deps
npm run dev
```

## Usage
1. Open http://localhost:5173
2. Upload a CSV or select a sample dataset
3. Click Start Analysis
4. Browse results as agents complete
5. Chat with results (appears after 4+ agents finish)
6. Download Excel report
