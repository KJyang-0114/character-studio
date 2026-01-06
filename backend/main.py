"""
Character Studio Backend - FastAPI Application
角色克隆工作室後端服務
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Character Studio API",
    description="角色克隆工作室 API 服務",
    version="1.0.0"
)

# CORS 設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """健康檢查端點"""
    return {"status": "ok", "message": "Character Studio API is running"}


@app.get("/health")
async def health_check():
    """健康檢查"""
    return {"status": "healthy"}


# Import and include routers
from app.routers import config_router, analyze_router

app.include_router(config_router.router, prefix="/api/config", tags=["config"])
app.include_router(analyze_router.router, prefix="/api/analyze", tags=["analyze"])
