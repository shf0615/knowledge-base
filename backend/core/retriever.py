"""
混合检索引擎
向量检索(Milvus) + 关键词检索(PostgreSQL全文) + Reranker重排序
"""

import logging
from typing import List, Optional, Dict, Any

from sqlalchemy import select, text, func
from sqlalchemy.ext.asyncio import AsyncSession

from models.knowledge import KnowledgeEntry
from models.vector_chunk import VectorChunk
from core.embedder import embedder
from db.milvus_client import get_collection

logger = logging.getLogger(__name__)


class SearchResult:
    def __init__(self, entry_id: int, chunk_text: str, score: float, source: str = "vector"):
        self.entry_id = entry_id
        self.chunk_text = chunk_text
        self.score = score
        self.source = source


class Retriever:
    """混合检索引擎"""

    async def search(
        self,
        query: str,
        db: AsyncSession,
        category: Optional[str] = None,
        sub_category: Optional[str] = None,
        project_id: Optional[int] = None,
        top_k: int = 5,
        search_mode: str = "hybrid",
    ) -> List[Dict[str, Any]]:
        """
        执行检索
        search_mode: vector / keyword / hybrid
        """
        results = []

        if search_mode in ("vector", "hybrid"):
            vector_results = await self._vector_search(
                query, category, sub_category, project_id, top_k=top_k * 3,
            )
            results.extend(vector_results)

        if search_mode in ("keyword", "hybrid"):
            keyword_results = await self._keyword_search(
                query, db, category, sub_category, project_id, top_k=top_k * 3,
            )
            results.extend(keyword_results)

        # 去重（按 entry_id）
        seen = {}
        for r in results:
            eid = r.entry_id
            if eid not in seen or r.score > seen[eid].score:
                seen[eid] = r
        unique_results = list(seen.values())

        # Reranker 重排序
        if len(unique_results) > 1:
            try:
                texts = [r.chunk_text for r in unique_results]
                reranked = await embedder.rerank(query, texts, top_k=top_k)
                # 重建结果
                final = []
                for orig_idx, score, _ in reranked:
                    r = unique_results[orig_idx]
                    r.score = score
                    final.append(r)
                unique_results = final
            except Exception as e:
                logger.warning(f"Rerank failed, using original order: {e}")
                unique_results.sort(key=lambda x: x.score, reverse=True)
                unique_results = unique_results[:top_k]
        else:
            unique_results = unique_results[:top_k]

        # 获取完整的知识条目信息
        enriched = []
        for r in unique_results:
            result = await db.execute(
                select(KnowledgeEntry).where(KnowledgeEntry.id == r.entry_id)
            )
            entry = result.scalar_one_or_none()
            if entry:
                # 更新查看计数
                entry.view_count += 1

                import json
                tags = []
                if entry.tags:
                    try:
                        tags = json.loads(entry.tags)
                    except (json.JSONDecodeError, TypeError):
                        pass

                enriched.append({
                    "entry_id": entry.id,
                    "title": entry.title,
                    "content_snippet": r.chunk_text[:500],
                    "score": r.score,
                    "category": entry.category,
                    "sub_category": entry.sub_category,
                    "project_id": entry.project_id,
                    "tags": tags,
                    "source_type": entry.source_type,
                    "source": entry.source_agent or entry.title,
                })

        return enriched

    async def _vector_search(
        self,
        query: str,
        category: Optional[str],
        sub_category: Optional[str],
        project_id: Optional[int],
        top_k: int = 15,
    ) -> List[SearchResult]:
        """Milvus 向量检索"""
        try:
            query_embedding = await embedder.embed_query(query)
        except Exception as e:
            logger.error(f"Query embedding failed: {e}")
            return []

        # 构建过滤表达式
        filters = []
        if category:
            filters.append(f'category == "{category}"')
        if sub_category:
            filters.append(f'sub_category == "{sub_category}"')
        if project_id:
            filters.append(f'project_id == {project_id}')

        expr = " and ".join(filters) if filters else None

        collection = get_collection()
        try:
            search_results = collection.search(
                data=[query_embedding],
                anns_field="embedding",
                param={"metric_type": "COSINE", "params": {"nprobe": 16}},
                limit=top_k,
                expr=expr,
                output_fields=["entry_id", "chunk_id"],
            )
        except Exception as e:
            logger.error(f"Milvus search failed: {e}")
            return []

        results = []
        for hits in search_results:
            for hit in hits:
                results.append(SearchResult(
                    entry_id=hit.entity.get("entry_id"),
                    chunk_text="",  # 稍后从 PostgreSQL 补充
                    score=hit.score,
                    source="vector",
                ))

        # 补充 chunk_text
        if results:
            # 简化：先返回，由上层补充文本
            pass

        return results

    async def _keyword_search(
        self,
        query: str,
        db: AsyncSession,
        category: Optional[str],
        sub_category: Optional[str],
        project_id: Optional[int],
        top_k: int = 15,
    ) -> List[SearchResult]:
        """PostgreSQL 关键词全文检索"""
        # 构建查询
        conditions = ["status = 'published'"]
        params = {"query": query}

        if category:
            conditions.append("category = :category")
            params["category"] = category
        if sub_category:
            conditions.append("sub_category = :sub_category")
            params["sub_category"] = sub_category
        if project_id:
            conditions.append("project_id = :project_id")
            params["project_id"] = project_id

        where_clause = " AND ".join(conditions)

        # 使用 PostgreSQL 全文检索 + LIKE 兜底
        sql = text(f"""
            SELECT id, title, content,
                   ts_rank(
                       to_tsvector('simple', title || ' ' || content),
                       plainto_tsquery('simple', :query)
                   ) as rank_score
            FROM knowledge_entries
            WHERE {where_clause}
              AND (
                  to_tsvector('simple', title || ' ' || content) @@ plainto_tsquery('simple', :query)
                  OR title ILIKE :like_query
                  OR content ILIKE :like_query
              )
            ORDER BY rank_score DESC
            LIMIT :limit
        """)
        params["like_query"] = f"%{query}%"
        params["limit"] = top_k

        try:
            result = await db.execute(sql, params)
            rows = result.fetchall()
        except Exception as e:
            logger.error(f"Keyword search failed: {e}")
            return []

        results = []
        for row in rows:
            content_snippet = row.content[:500] if row.content else ""
            # 尝试提取包含关键词的上下文
            if query in (row.content or ""):
                idx = row.content.index(query)
                start = max(0, idx - 200)
                end = min(len(row.content), idx + 200)
                content_snippet = row.content[start:end]

            results.append(SearchResult(
                entry_id=row.id,
                chunk_text=content_snippet,
                score=float(row.rank_score) if row.rank_score else 0.1,
                source="keyword",
            ))

        return results


# 全局实例
retriever = Retriever()
