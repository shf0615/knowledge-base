"""知识条目相关 Schema"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel


class KnowledgeCreate(BaseModel):
    title: str
    content: str
    category: str  # 需求/方案/开发/问题
    sub_category: Optional[str] = None
    project_id: Optional[int] = None
    priority: int = 0
    tags: Optional[List[str]] = None
    source_type: str = "manual_upload"
    source_agent: Optional[str] = None
    workflow_stage: Optional[str] = None


class KnowledgeUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    sub_category: Optional[str] = None
    project_id: Optional[int] = None
    priority: Optional[int] = None
    tags: Optional[List[str]] = None
    status: Optional[str] = None


class KnowledgeResponse(BaseModel):
    id: int
    title: str
    content: str
    summary: Optional[str]
    category: str
    sub_category: Optional[str]
    project_id: Optional[int]
    priority: int
    tags: Optional[List[str]]
    source_type: str
    source_agent: Optional[str]
    uploaded_by: Optional[int]
    workflow_stage: Optional[str]
    status: str
    quality_score: Optional[float]
    view_count: int
    use_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class KnowledgeListResponse(BaseModel):
    items: List[KnowledgeResponse]
    total: int
    page: int
    page_size: int


class ReviewAction(BaseModel):
    action: str  # approve/reject/archive
    comment: Optional[str] = None
