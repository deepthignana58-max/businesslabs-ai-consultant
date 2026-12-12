
from fastapi import FastAPI

from task1_knowledge_brain.app.api.routes import router

app = FastAPI(
    title="BusinessLabs AI Tech Consultant",
    description="Knowledge Brain API for Brilliant Directories support articles",
    version="1.0.0",
)

app.include_router(router)

@app.get("/")
async def root():
    return {
        "message": "Knowledge Brain API is running!",
        "status": "healthy",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "knowledge-brain",
    }
