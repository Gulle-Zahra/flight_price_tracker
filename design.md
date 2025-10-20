
#  System Design — Flight Price Tracker

##  Objective
To design and automate a system that tracks and simulates flight ticket prices over time for different routes and airlines.


##  Architecture Overview

Components:
- **FastAPI** — REST API framework
- **MongoDB** — Stores flight data and time-series prices
- **Docker** — Containerized environment for easy deployment
- **Hybrid Search Engine** — Combines BM25 + Semantic (TF-IDF cosine) for powerful route/airline search

## Workflow

1. Seed Database: 
   `/seed` populates MongoDB with 10 sample flights.

2. Flight Creation:  
   `/flights` allows adding new flights manually.

3. Automated Tracking: 
   `/auto-track` simulates and stores price changes every 15 days 

4. Data Retrieval: 
   `/track/series?route=XYZ→ABC` returns time-series price data.

5. Hybrid Search:  
   `/search?q=route_name` ranks results using weighted BM25 + cosine similarity.


##  Hybrid Ranking Formula
Final Score = α * BM25 + (1 - α) * SemanticScore
Default α = 0.7 , based on experimental tuning for best balance.

##  End-to-End Flow
User Input → API Request → MongoDB  → Processing (Price/Hybrid Search) → JSON Output


## Tech Stack
- Python 
- FastAPI
- Motor 
- scikit-learn
- rank-bm25
- Docker