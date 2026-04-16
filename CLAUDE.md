# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Receipt Expense Tracker — a lightweight web app that uses Upstage Vision LLM (via LangChain) to OCR receipts and convert them into structured expense records. No database; JSON file storage only. 1-day sprint MVP targeting Korean/English receipts.

## Project Structure (target layout)

```
receipt-tracker/
├── frontend/                 # React + Vite + TailwindCSS
│   ├── src/
│   │   ├── pages/            # Dashboard, UploadPage, ExpenseDetail
│   │   ├── components/       # SummaryCard, ExpenseList, DropZone, ParsePreview, etc.
│   │   └── api/              # Axios instance (VITE_API_BASE_URL)
│   ├── package.json
│   └── vite.config.js
├── backend/                  # Python FastAPI
│   ├── main.py
│   ├── routers/
│   ├── services/             # LangChain + Upstage OCR logic
│   ├── data/
│   │   └── expenses.json     # Append-only expense records
│   └── requirements.txt
├── vercel.json               # Routes /api/* → backend, /* → frontend dist
└── .env                      # UPSTAGE_API_KEY, GITHUB_API_KEY (never commit)
```

## Development Commands

### Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev          # dev server on http://localhost:5173
npm run build        # production build to dist/
npm run preview      # preview production build locally
```

### Environment Variables
| Variable | Where | Purpose |
|---|---|---|
| `UPSTAGE_API_KEY` | `.env` / Vercel | Upstage Vision LLM auth |
| `VITE_API_BASE_URL` | `.env` / Vercel | Backend API base URL injected at frontend build time |
| `DATA_FILE_PATH` | Vercel | Path to `expenses.json` on backend |

## Architecture

### Request Flow
1. User uploads receipt (JPG/PNG/PDF, max 10 MB) via React `DropZone`
2. Frontend `POST /api/upload` with `multipart/form-data`
3. Backend: PIL/pdf2image → Base64 encode → LangChain chain → `ChatUpstage` (model: `document-digitization-vision`)
4. LangChain output parser returns structured JSON → appended to `expenses.json`
5. Frontend displays parsed result in `ParsePreview`; dashboard reads `GET /api/expenses`

### LangChain Chain
```
image bytes → Base64
  → ChatUpstage with system prompt "respond in JSON only"
  → LangChain OutputParser
  → expenses.json append
```

### Expense JSON Schema
```json
{
  "id": "uuid-v4",
  "created_at": "ISO8601",
  "store_name": "...",
  "receipt_date": "YYYY-MM-DD",
  "receipt_time": "HH:MM",
  "category": "식료품",
  "items": [{ "name": "...", "quantity": 1, "unit_price": 0, "total_price": 0 }],
  "subtotal": 0, "discount": 0, "tax": 0, "total_amount": 0,
  "payment_method": "신용카드",
  "raw_image_path": "uploads/..."
}
```

## API Endpoints
| Method | Path | Description |
|---|---|---|
| `POST` | `/api/upload` | Upload receipt → OCR parse → return JSON |
| `GET` | `/api/expenses` | List expenses (`?from=&to=` date filter) |
| `DELETE` | `/api/expenses/{id}` | Delete an expense |
| `PUT` | `/api/expenses/{id}` | Edit an expense |
| `GET` | `/api/summary` | Totals and category breakdown (`?month=`) |

## Key Constraints

**Vercel file persistence**: Serverless functions do not persist the filesystem between requests. For MVP, use one of:
- `localStorage` on the client (easiest)
- Deploy backend to Railway/Render instead of Vercel
- Vercel KV (Redis) as the store

**Supported receipts**: Korean and English only. No auth/multi-user in v1.

**Test assets**: Sample receipt images (E-Mart, Starbucks, CU, etc.) are in `images/` for manual OCR testing.

## Deployment (Vercel)
```json
// vercel.json
{
  "builds": [
    { "src": "frontend/package.json", "use": "@vercel/static-build" },
    { "src": "backend/main.py", "use": "@vercel/python" }
  ],
  "routes": [
    { "src": "/api/(.*)", "dest": "backend/main.py" },
    { "src": "/(.*)", "dest": "frontend/dist/$1" }
  ]
}
```
Push to `main` triggers automatic Vercel redeploy.
