"""
Embedding 服务 - 提供文本向量化和重排序能力
基于 bge-large-zh-v1.5 (Embedding) 和 bge-reranker-v2-m3 (Reranker)
CPU 推理模式
"""

import os
import logging
from typing import List, Optional
from contextlib import asynccontextmanager

import numpy as np
import torch
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer, CrossEncoder

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 全局模型实例
embed_model: Optional[SentenceTransformer] = None
reranker_model: Optional[CrossEncoder] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时加载模型"""
    global embed_model, reranker_model

    model_path = os.getenv("MODEL_PATH", "/models/bge-large-zh-v1.5")
    reranker_path = os.getenv("RERANKER_MODEL_PATH", "/models/bge-reranker-v2-m3")
    device = os.getenv("DEVICE", "cpu")

    logger.info(f"Loading embedding model from {model_path} on {device}...")
    try:
        embed_model = SentenceTransformer(model_path, device=device)
        logger.info(f"Embedding model loaded. Dimension: {embed_model.get_sentence_embedding_dimension()}")
    except Exception as e:
        logger.error(f"Failed to load embedding model: {e}")
        # 尝试从 HuggingFace 下载
        logger.info("Trying to download BAAI/bge-large-zh-v1.5 from HuggingFace...")
        embed_model = SentenceTransformer("BAAI/bge-large-zh-v1.5", device=device)
        logger.info("Embedding model downloaded and loaded.")

    logger.info(f"Loading reranker model from {reranker_path} on {device}...")
    try:
        reranker_model = CrossEncoder(reranker_path, device=device)
        logger.info("Reranker model loaded.")
    except Exception as e:
        logger.warning(f"Failed to load reranker model: {e}. Reranker will be unavailable.")
        reranker_model = None

    yield

    # 清理
    embed_model = None
    reranker_model = None
    logger.info("Models unloaded.")


app = FastAPI(title="Knowledge Base Embedding Service", lifespan=lifespan)


# ============================================
# 请求/响应模型
# ============================================

class EmbedRequest(BaseModel):
    texts: List[str]
    instruction: Optional[str] = None  # bge 模型支持 instruction prefix


class EmbedResponse(BaseModel):
    embeddings: List[List[float]]
    dimension: int


class RerankRequest(BaseModel):
    query: str
    documents: List[str]
    top_k: Optional[int] = None


class RerankResult(BaseModel):
    index: int
    score: float
    text: str


class RerankResponse(BaseModel):
    results: List[RerankResult]


# ============================================
# API 端点
# ============================================

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "embed_model_loaded": embed_model is not None,
        "reranker_model_loaded": reranker_model is not None,
    }


@app.post("/embed", response_model=EmbedResponse)
async def embed(request: EmbedRequest):
    """文本向量化"""
    if embed_model is None:
        raise HTTPException(status_code=503, detail="Embedding model not loaded")

    if not request.texts:
        raise HTTPException(status_code=400, detail="texts cannot be empty")

    if len(request.texts) > 256:
        raise HTTPException(status_code=400, detail="Maximum 256 texts per request")

    try:
        # bge 模型推荐对 query 加 instruction 前缀
        texts = request.texts
        if request.instruction:
            texts = [request.instruction + t for t in texts]

        embeddings = embed_model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False,
            batch_size=32,
        )

        return EmbedResponse(
            embeddings=embeddings.tolist(),
            dimension=embeddings.shape[1],
        )
    except Exception as e:
        logger.error(f"Embedding error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/rerank", response_model=RerankResponse)
async def rerank(request: RerankRequest):
    """重排序"""
    if reranker_model is None:
        raise HTTPException(status_code=503, detail="Reranker model not loaded")

    if not request.documents:
        raise HTTPException(status_code=400, detail="documents cannot be empty")

    try:
        pairs = [[request.query, doc] for doc in request.documents]
        scores = reranker_model.predict(pairs, show_progress_bar=False)

        # 排序
        results = []
        for i, (score, doc) in enumerate(zip(scores, request.documents)):
            results.append(RerankResult(
                index=i,
                score=float(score),
                text=doc,
            ))

        results.sort(key=lambda x: x.score, reverse=True)

        if request.top_k:
            results = results[:request.top_k]

        return RerankResponse(results=results)
    except Exception as e:
        logger.error(f"Rerank error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
