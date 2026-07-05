import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.auth import router as auth_router
from app.api.documents import router as documents_router
from app.api.chat import router as chat_router
from app.api.charts import router as charts_router
from app.api.exports import router as exports_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="DocuMind AI",
    description="AI-powered document assistant using RAG",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://docu-mind-ai-gilt.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ==========================================================
# Create folder for generated charts if it doesn't exist
# ==========================================================

os.makedirs("generated_charts", exist_ok=True)

# ==========================================================
# Serve generated charts as static files
# Accessible at:
# http://127.0.0.1:8000/generated_charts/<chart_name>.png
# ==========================================================

app.mount(
    "/generated_charts",
    StaticFiles(directory="generated_charts"),
    name="generated_charts",
)

# ==========================================================
# Register API Routers
# ==========================================================

app.include_router(auth_router)
app.include_router(documents_router)
app.include_router(chat_router)
app.include_router(charts_router)
app.include_router(exports_router)
# ==========================================================
# Root Endpoint
# ==========================================================

@app.get("/")
def root():
    return {
        "message": "Welcome to DocuMind AI"
    }


# ==========================================================
# Health Check
# ==========================================================

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "DocuMind AI Backend",
    }