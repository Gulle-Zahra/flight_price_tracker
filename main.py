
import uvicorn
from fastapi import FastAPI
from app.routes import router
from app.searcher import searcher
import asyncio

app = FastAPI(title="Flight Price Tracker ")
app.include_router(router)

@app.get("/")
def home():
    return {"message": "Flight Price Tracker API is running successfully."} 

@app.on_event("startup")
async def startup_event():
    
    await searcher.rebuild()

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
