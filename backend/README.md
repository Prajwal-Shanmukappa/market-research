# Market Research Assistant — Backend

Node.js / Express API server that proxies Gemini AI calls and serves market data to the frontend.

## Setup

```bash
cd backend
npm install
```

Create a `.env` file in the `backend/` folder (already included):
```
GEMINI_API_KEY=AQ.Ab8RN6Lefv8vGsXAP3oWpiE6StE2ipVY_gJteE_UL6KnSjmJtg
GEMINI_MODEL=gemini-2.0-flash-lite
PORT=3001
FRONTEND_ORIGIN=http://127.0.0.1:5500
```

## Run

```bash
# Production
npm start

# Development (auto-restart on file change)
npm run dev
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET`  | `/api/health` | Health check — returns status and model name |
| `POST` | `/api/chat` | Send `{ message }`, get `{ reply }` from Gemini |
| `GET`  | `/api/market/kpis` | Dashboard KPI tiles |
| `GET`  | `/api/market/sentiment` | NLP sentiment breakdown |
| `GET`  | `/api/market/forecasts` | Demand forecast by segment |
| `GET`  | `/api/market/competitors` | Competitor intelligence data |
| `GET`  | `/api/market/alerts` | Predictive alerts |
| `GET`  | `/api/market/snapshots` | Historical market snapshots |

## Folder Structure

```
backend/
├── server.js                  # Entry point
├── package.json
├── .env                       # API keys (do not commit)
├── config/
│   └── gemini.js              # Gemini API config & system prompt
├── controllers/
│   ├── chatController.js      # Gemini chat handler
│   └── marketController.js    # Market data handlers
├── routes/
│   ├── chat.js                # POST /api/chat
│   └── market.js              # GET  /api/market/*
└── middleware/
    ├── errorHandler.js        # Global error handler
    └── requestLogger.js       # Request/response logger
```

## Frontend Integration

The frontend (`market-research/index.html`) sends chat messages to:
```
POST http://localhost:3001/api/chat
Content-Type: application/json

{ "message": "What are the top market trends?" }
```
