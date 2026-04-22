"""
知识库后端 - FastAPI 入口
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from db.postgres import init_db, close_db
from db.milvus_client import init_milvus, close_milvus
from db.minio_client import init_minio
from api import auth, users, projects, knowledge, search, upload, stats

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info("Starting Knowledge Base API...")

    # 初始化数据库连接
    await init_db()
    logger.info("PostgreSQL connected.")

    # 初始化 Milvus
    init_milvus()
    logger.info("Milvus connected.")

    # 初始化 MinIO
    init_minio()
    logger.info("MinIO connected.")

    yield

    # 关闭连接
    await close_db()
    close_milvus()
    logger.info("Connections closed.")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="企业级 AI 知识库系统 API",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 路由注册
app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/v1/users", tags=["用户管理"])
app.include_router(projects.router, prefix="/api/v1/projects", tags=["项目管理"])
app.include_router(knowledge.router, prefix="/api/v1/knowledge", tags=["知识管理"])
app.include_router(search.router, prefix="/api/v1/search", tags=["检索"])
app.include_router(upload.router, prefix="/api/v1/upload", tags=["上传"])
app.include_router(stats.router, prefix="/api/v1/stats", tags=["统计"])


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "knowledge-base-backend"}
