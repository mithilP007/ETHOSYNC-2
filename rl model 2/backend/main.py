from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.endpoints import router as api_router
from models import SQLModel
from sqlmodel import create_engine
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI(
    title="Ω-GELIN API",
    description="Universal Ethical Logistics Intelligence Platform (Scaffold)",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database Setup (SQLite for scaffold)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./gelin.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)

app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "Welcome to Ω-GELIN API. See /docs for documentation."}
