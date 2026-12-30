
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api import router

app = FastAPI(
    title="ReeboTalks API",
    description="AI-powered Conversational UPI Data Analysis",
    version="1.0.0"
)

# Allow frontend development requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(
    router,
    prefix="/api",
    tags=["Chat"]
)


@app.get("/")
def home():
    return {
        "message": "Welcome to ReeboTalks API!",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
