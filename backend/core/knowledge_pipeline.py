"""
知识处理管道
串联：文件读取 → 解析 → 分块 → 向量化 → 写入 Milvus + PostgreSQL
"""

import json
import logging
from typing import Optional, List

from sqlalchemy.ext.asyncio import AsyncSession

from models.knowledge import KnowledgeEntry
from models.vector_chunk import VectorChunk
from core.document_parser import DocumentParser
from core.chunker import Chunker, TextChunk
from core.embedder import embedder
from db.milvus_client import get_collection

logger = logging.getLogger(__name__)


class KnowledgePipeline:
    """知识处理管道"""

    @staticmethod
    async def process_file(
        file_path: str,
        file_type: str,
        title: str,
        category: str,
        sub_category: Optional[str],
        project_id: Optional[int],
        priority: int,
        tags: Optional[List[str]],
        source_type: str,
        source_agent: Optional[str],
        uploaded_by: Optional[int],
        workflow_stage: Optional[str],
        db: AsyncSession,
    ) -> KnowledgeEntry:
        """完整处理管道：解析 → 分块 → 向量化 → 入库"""

        # 1. 文档解析
        logger.info(f"Parsing document: {file_path}")
        parsed = DocumentParser.parse(file_path, file_type)

        # 2. 创建知识条目
        entry = KnowledgeEntry(
            title=title,
            content=parsed.text[:50000],  # 限制存储大小
            summary=parsed.text[:500],
            category=category,
            sub_category=sub_category,
            project_id=project_id,
            priority=priority,
            tags=json.dumps(tags or [], ensure_ascii=False),
            source_type=source_type,
            source_agent=source_agent,
            uploaded_by=uploaded_by,
            workflow_stage=workflow_stage,
            status="published",
        )
        db.add(entry)
        await db.flush()
        await db.refresh(entry)
        logger.info(f"Knowledge entry created: id={entry.id}")

        # 3. 分块
        chunks = Chunker.chunk_document(
            text=parsed.text,
            sections=parsed.sections,
            file_type=file_type,
            doc_title=title,
        )
        logger.info(f"Document chunked into {len(chunks)} chunks")

        if not chunks:
            return entry

        # 4. 向量化
        chunk_texts = [c.text for c in chunks]
        try:
            embeddings = await embedder.embed_documents(chunk_texts)
        except Exception as e:
            logger.error(f"Embedding failed: {e}")
            # 即使向量化失败，知识条目仍保留（可后续重试）
            return entry

        # 5. 写入 Milvus
        collection = get_collection()
        milvus_data = [
            [entry.id] * len(chunks),                              # entry_id
            [0] * len(chunks),                                     # chunk_id (稍后更新)
            embeddings,                                            # embedding
            [category] * len(chunks),                              # category
            [sub_category or ""] * len(chunks),                    # sub_category
            [project_id or 0] * len(chunks),                       # project_id
            [priority] * len(chunks),                              # priority
        ]

        mr = collection.insert(milvus_data)
        milvus_ids = mr.primary_keys
        logger.info(f"Inserted {len(milvus_ids)} vectors into Milvus")

        # 6. 写入 PostgreSQL 分块记录
        for i, (chunk, milvus_id) in enumerate(zip(chunks, milvus_ids)):
            vc = VectorChunk(
                entry_id=entry.id,
                chunk_text=chunk.text,
                chunk_index=chunk.index,
                parent_context=chunk.parent_context,
                milvus_id=milvus_id,
                token_count=chunk.token_count,
            )
            db.add(vc)

        await db.flush()
        logger.info(f"Pipeline complete for entry {entry.id}")
        return entry

    @staticmethod
    async def process_text(
        title: str,
        content: str,
        category: str,
        sub_category: Optional[str],
        project_id: Optional[int],
        priority: int,
        tags: Optional[List[str]],
        source_type: str,
        source_agent: Optional[str],
        uploaded_by: Optional[int],
        workflow_stage: Optional[str],
        db: AsyncSession,
    ) -> KnowledgeEntry:
        """处理纯文本（Agent 自动沉淀路径）"""

        # 创建知识条目
        entry = KnowledgeEntry(
            title=title,
            content=content[:50000],
            summary=content[:500],
            category=category,
            sub_category=sub_category,
            project_id=project_id,
            priority=priority,
            tags=json.dumps(tags or [], ensure_ascii=False),
            source_type=source_type,
            source_agent=source_agent,
            uploaded_by=uploaded_by,
            workflow_stage=workflow_stage,
            status="published",
        )
        db.add(entry)
        await db.flush()
        await db.refresh(entry)

        # 分块
        chunks = Chunker.chunk_document(text=content, doc_title=title)

        if not chunks:
            return entry

        # 向量化
        chunk_texts = [c.text for c in chunks]
        try:
            embeddings = await embedder.embed_documents(chunk_texts)
        except Exception as e:
            logger.error(f"Embedding failed: {e}")
            return entry

        # 写入 Milvus
        collection = get_collection()
        milvus_data = [
            [entry.id] * len(chunks),
            [0] * len(chunks),
            embeddings,
            [category] * len(chunks),
            [sub_category or ""] * len(chunks),
            [project_id or 0] * len(chunks),
            [priority] * len(chunks),
        ]
        mr = collection.insert(milvus_data)
        milvus_ids = mr.primary_keys

        # 写入分块记录
        for chunk, milvus_id in zip(chunks, milvus_ids):
            vc = VectorChunk(
                entry_id=entry.id,
                chunk_text=chunk.text,
                chunk_index=chunk.index,
                parent_context=chunk.parent_context,
                milvus_id=milvus_id,
                token_count=chunk.token_count,
            )
            db.add(vc)

        await db.flush()
        return entry


pipeline = KnowledgePipeline()
