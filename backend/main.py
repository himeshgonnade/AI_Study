"""AI Study Planner — FastAPI Backend."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import connect_db, close_db
from routers import syllabus_router, planner_router, progress_router, quiz_router, chat_router, document_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle — connect/disconnect MongoDB."""
    await connect_db()
    yield
    await close_db()


app = FastAPI(
    title="AI Study Planner",
    description="AI-powered study planning, scheduling, quizzes, and motivation tracking",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(syllabus_router.router)
app.include_router(planner_router.router)
app.include_router(progress_router.router)
app.include_router(quiz_router.router)
app.include_router(chat_router.router)
app.include_router(document_router.router)


@app.get("/")
async def root():
    return {
        "app": "AI Study Planner",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
