"""检索相关 Schema"""

from typing import Optional, List
from pydantic import BaseModel


class SearchRequest(BaseModel):
    query: str
    category: Optional[str] = None
    sub_category: Optional[str] = None
    project_id: Optional[int] = None
    top_k: int = 5
    search_mode: Optional[str] = "hybrid"  # vector/keyword/hybrid


class SearchResultItem(BaseModel):
    entry_id: int
    title: str
    content_snippet: str
    score: float
    category: str
    sub_category: Optional[str]
    project_id: Optional[int]
    tags: Optional[List[str]]
    source_type: str
    source: Optional[str]  # 原文件名或Agent名


class SearchResponse(BaseModel):
    results: List[SearchResultItem]
    total: int
    query: str
    search_mode: str
