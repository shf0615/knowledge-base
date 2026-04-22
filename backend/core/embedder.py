"""
Embedding 客户端
对接 embedding-server 的 /embed 和 /rerank 接口
"""

import logging
from typing import List, Optional, Tuple

import httpx

from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class EmbedderClient:
    """Embedding 服务客户端"""

    def __init__(self, base_url: str = None):
        self.base_url = base_url or settings.EMBEDDING_SERVICE_URL

    async def embed(
        self,
        texts: List[str],
        instruction: Optional[str] = None,
    ) -> List[List[float]]:
        """文本向量化"""
        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                f"{self.base_url}/embed",
                json={"texts": texts, "instruction": instruction},
            )
            resp.raise_for_status()
            data = resp.json()
            return data["embeddings"]

    async def embed_query(self, query: str) -> List[float]:
        """查询向量化（带 instruction prefix）"""
        embeddings = await self.embed(
            [query],
            instruction="为这个句子生成表示以用于检索相关文章：",
        )
        return embeddings[0]

    async def embed_documents(self, documents: List[str]) -> List[List[float]]:
        """文档向量化（批量，不加 instruction）"""
        if not documents:
            return []

        # 分批处理，每批最多 64 条
        all_embeddings = []
        batch_size = 64
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            embeddings = await self.embed(batch)
            all_embeddings.extend(embeddings)

        return all_embeddings

    async def rerank(
        self,
        query: str,
        documents: List[str],
        top_k: Optional[int] = None,
    ) -> List[Tuple[int, float, str]]:
        """重排序，返回 [(原始index, 分数, 文本)]"""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(
                    f"{self.base_url}/rerank",
                    json={"query": query, "documents": documents, "top_k": top_k},
                )
                resp.raise_for_status()
                data = resp.json()
                return [(r["index"], r["score"], r["text"]) for r in data["results"]]
        except Exception as e:
            logger.warning(f"Reranker unavailable, returning original order: {e}")
            # 降级：返回原始顺序
            results = [(i, 1.0 - i * 0.01, doc) for i, doc in enumerate(documents)]
            if top_k:
                results = results[:top_k]
            return results


# 全局实例
embedder = EmbedderClient()
