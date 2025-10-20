## Database Schema (MongoDB)
Each flight document has the following structure:

{
  "_id": "ObjectId",
  "route": "LHE→BKK",
  "airline": "Thai Airways",
  "flight_date": "2026-01-01",
  "tracking_start": "2025-07-01",
  "interval_days": 15,
  "prices": [
    {"date": "2025-07-01", "price": 670},
    {"date": "2025-07-16", "price": 678},
    {"date": "2025-08-01", "price": 712}
  ],
  "auto_generated": true
}

## API Design

POST /seed — Seed database with 10 flights

POST /flights — Add a new flight manually

GET /flights — List all flights

GET /flights/{flight_id} — Retrieve specific flight details

GET /track/series?route=LHE→BKK — Get price time-series for a route

POST /auto-track — Automatically generate and track flight prices

GET /search?q=LHE→BKK&alpha=0.7 — Perform hybrid search (BM25 + Semantic)

## Hybrid Ranking Optimization

We tuned the hybrid search formula:
score = α * BM25 + (1 - α) * Cosine

By testing α = 0.3, 0.5, 0.7, and 0.9, **α = 0.7** gave the best balance between keyword accuracy and semantic context.

**Final choice:** α = 0.7 (70% BM25, 30% Semantic)

### 1. Start the system
From the repo root:

docker compose up --build -d
