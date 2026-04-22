"""知识条目 CRUD API"""

import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from db.postgres import get_db
from models.user import User
from models.knowledge import KnowledgeEntry
from models.review_log import ReviewLog
from schemas.knowledge import (
    KnowledgeCreate, KnowledgeUpdate, KnowledgeResponse,
    KnowledgeListResponse, ReviewAction,
)
from core.knowledge_pipeline import pipeline
from utils.security import get_current_user, require_role
from utils.pagination import paginate_params

router = APIRouter()


def _entry_to_response(entry: KnowledgeEntry) -> KnowledgeResponse:
    tags = []
    if entry.tags:
        try:
            tags = json.loads(entry.tags)
        except (json.JSONDecodeError, TypeError):
            pass
    return KnowledgeResponse(
        id=entry.id,
        title=entry.title,
        content=entry.content,
        summary=entry.summary,
        category=entry.category,
        sub_category=entry.sub_category,
        project_id=entry.project_id,
        priority=entry.priority,
        tags=tags,
        source_type=entry.source_type,
        source_agent=entry.source_agent,
        uploaded_by=entry.uploaded_by,
        workflow_stage=entry.workflow_stage,
        status=entry.status,
        quality_score=entry.quality_score,
        view_count=entry.view_count,
        use_count=entry.use_count,
        created_at=entry.created_at,
        updated_at=entry.updated_at,
    )


@router.get("/", response_model=KnowledgeListResponse)
async def list_knowledge(
    category: Optional[str] = Query(None),
    sub_category: Optional[str] = Query(None),
    project_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """知识条目列表"""
    query = select(KnowledgeEntry)
    count_query = select(func.count(KnowledgeEntry.id))

    # 过滤条件
    if category:
        query = query.where(KnowledgeEntry.category == category)
        count_query = count_query.where(KnowledgeEntry.category == category)
    if sub_category:
        query = query.where(KnowledgeEntry.sub_category == sub_category)
        count_query = count_query.where(KnowledgeEntry.sub_category == sub_category)
    if project_id:
        query = query.where(KnowledgeEntry.project_id == project_id)
        count_query = count_query.where(KnowledgeEntry.project_id == project_id)
    if status:
        query = query.where(KnowledgeEntry.status == status)
        count_query = count_query.where(KnowledgeEntry.status == status)

    # 总数
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # 分页
    p = paginate_params(page, page_size)
    query = query.order_by(KnowledgeEntry.created_at.desc()).offset(p["offset"]).limit(p["limit"])

    result = await db.execute(query)
    items = [_entry_to_response(e) for e in result.scalars().all()]

    return KnowledgeListResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/{entry_id}", response_model=KnowledgeResponse)
async def get_knowledge(
    entry_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取单条知识详情"""
    result = await db.execute(select(KnowledgeEntry).where(KnowledgeEntry.id == entry_id))
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="知识条目不存在")

    entry.view_count += 1
    return _entry_to_response(entry)


@router.post("/", response_model=KnowledgeResponse)
async def create_knowledge(
    req: KnowledgeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建知识条目（纯文本）"""
    entry = await pipeline.process_text(
        title=req.title,
        content=req.content,
        category=req.category,
        sub_category=req.sub_category,
        project_id=req.project_id,
        priority=req.priority,
        tags=req.tags,
        source_type=req.source_type,
        source_agent=req.source_agent,
        uploaded_by=current_user.id,
        workflow_stage=req.workflow_stage,
        db=db,
    )
    return _entry_to_response(entry)


@router.put("/{entry_id}", response_model=KnowledgeResponse)
async def update_knowledge(
    entry_id: int,
    req: KnowledgeUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新知识条目"""
    result = await db.execute(select(KnowledgeEntry).where(KnowledgeEntry.id == entry_id))
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="知识条目不存在")

    update_data = req.model_dump(exclude_unset=True)
    if "tags" in update_data and update_data["tags"] is not None:
        update_data["tags"] = json.dumps(update_data["tags"], ensure_ascii=False)

    for field, value in update_data.items():
        setattr(entry, field, value)

    await db.flush()
    await db.refresh(entry)
    return _entry_to_response(entry)


@router.delete("/{entry_id}")
async def delete_knowledge(
    entry_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("superadmin", "project_admin")),
):
    """删除知识条目（需管理员权限）"""
    result = await db.execute(select(KnowledgeEntry).where(KnowledgeEntry.id == entry_id))
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="知识条目不存在")

    # 删除 Milvus 中的向量
    try:
        from db.milvus_client import delete_by_entry_id
        delete_by_entry_id(entry_id)
    except Exception:
        pass  # Milvus 清理失败不阻塞主流程

    await db.delete(entry)
    return {"message": "删除成功"}


@router.post("/{entry_id}/review")
async def review_knowledge(
    entry_id: int,
    req: ReviewAction,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("superadmin", "project_admin")),
):
    """审核知识条目"""
    result = await db.execute(select(KnowledgeEntry).where(KnowledgeEntry.id == entry_id))
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="知识条目不存在")

    if req.action == "approve":
        entry.status = "published"
    elif req.action == "reject":
        entry.status = "draft"
    elif req.action == "archive":
        entry.status = "archived"

    # 记录审核日志
    log = ReviewLog(
        entry_id=entry_id,
        reviewer_id=current_user.id,
        action=req.action,
        comment=req.comment,
    )
    db.add(log)
    return {"message": f"审核操作 {req.action} 完成"}
