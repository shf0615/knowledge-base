"""
分块策略引擎
针对不同知识类型采用不同分块策略
"""

import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class TextChunk:
    """文本块"""
    def __init__(self, text: str, index: int, parent_context: str = ""):
        self.text = text
        self.index = index
        self.parent_context = parent_context  # 父级上下文（文档标题+章节标题）
        self.token_count = len(text) // 2  # 粗略估算中文 token


class Chunker:
    """分块引擎"""

    DEFAULT_CHUNK_SIZE = 512  # 目标块大小(字符)
    DEFAULT_OVERLAP = 50
    MAX_CHUNK_SIZE = 2000

    @classmethod
    def chunk_document(
        cls,
        text: str,
        sections: List[Dict] = None,
        file_type: str = "text",
        doc_title: str = "",
        chunk_size: int = None,
        overlap: int = None,
    ) -> List[TextChunk]:
        """
        对文档进行分块
        优先按 sections 分块（如果有结构化章节信息），否则按固定大小分块
        """
        chunk_size = chunk_size or cls.DEFAULT_CHUNK_SIZE
        overlap = overlap or cls.DEFAULT_OVERLAP

        # 代码文件按函数分块
        if file_type in ("c", "h", "cpp", "hpp", "py", "java", "go", "rs", "js", "ts"):
            return cls._chunk_by_sections(sections or [], doc_title, chunk_size)

        # 有章节结构的文档按章节分块
        if sections:
            return cls._chunk_by_sections(sections, doc_title, chunk_size)

        # 兜底：固定大小+重叠分块
        return cls._chunk_fixed_size(text, doc_title, chunk_size, overlap)

    @classmethod
    def _chunk_by_sections(
        cls,
        sections: List[Dict],
        doc_title: str,
        max_chunk_size: int,
    ) -> List[TextChunk]:
        """按章节分块，过长的章节再做二次分块"""
        chunks = []
        index = 0

        for section in sections:
            title = section.get("title", "")
            content = section.get("content", "")
            parent_context = f"{doc_title} > {title}" if doc_title else title

            if not content.strip():
                continue

            if len(content) <= max_chunk_size:
                # 章节内容在目标大小内，直接作为一块
                chunk_text = f"{title}\n\n{content}" if title else content
                chunks.append(TextChunk(
                    text=chunk_text.strip(),
                    index=index,
                    parent_context=parent_context,
                ))
                index += 1
            else:
                # 章节过长，按固定大小再分
                sub_chunks = cls._chunk_fixed_size(content, parent_context, max_chunk_size, 50)
                for sc in sub_chunks:
                    sc.index = index
                    index += 1
                chunks.extend(sub_chunks)

        # 如果没有任何 chunk（sections 为空），对原始文本兜底
        if not chunks and doc_title:
            return cls._chunk_fixed_size(doc_title, "", max_chunk_size, 50)

        return chunks

    @classmethod
    def _chunk_fixed_size(
        cls,
        text: str,
        parent_context: str,
        chunk_size: int,
        overlap: int,
    ) -> List[TextChunk]:
        """固定大小+重叠分块"""
        chunks = []
        if not text.strip():
            return chunks

        # 优先按段落分割
        paragraphs = text.split("\n\n")
        current_chunk = ""
        index = 0

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            if len(current_chunk) + len(para) + 2 <= chunk_size:
                current_chunk += ("\n\n" + para if current_chunk else para)
            else:
                if current_chunk:
                    chunks.append(TextChunk(
                        text=current_chunk.strip(),
                        index=index,
                        parent_context=parent_context,
                    ))
                    index += 1

                    # 重叠：保留上一块的末尾
                    if overlap > 0 and len(current_chunk) > overlap:
                        current_chunk = current_chunk[-overlap:] + "\n\n" + para
                    else:
                        current_chunk = para
                else:
                    # 单段就超长，按字符硬切
                    for i in range(0, len(para), chunk_size - overlap):
                        chunk_text = para[i:i + chunk_size]
                        chunks.append(TextChunk(
                            text=chunk_text.strip(),
                            index=index,
                            parent_context=parent_context,
                        ))
                        index += 1
                    current_chunk = ""

        # 最后一块
        if current_chunk.strip():
            chunks.append(TextChunk(
                text=current_chunk.strip(),
                index=index,
                parent_context=parent_context,
            ))

        return chunks
