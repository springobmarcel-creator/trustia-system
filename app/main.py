from fastapi import FastAPI
from app.api import review

app = FastAPI()

@app.get("/")
async def root():
    return {"status": "Trustia System läuft 🚀"}

app.include_router(review.router)
