from fastapi import FastAPI
from dotenv import load_dotenv
from app.api.endpoints import router

# Load environment variables from .env file
load_dotenv()

app = FastAPI(title="PR Review Agent")
app.include_router(router, prefix="/api")


@app.get("/health")
async def health():
    return {"status": "ok"}
