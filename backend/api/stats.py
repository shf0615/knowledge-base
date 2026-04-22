"""统计看板 API"""

from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from db.postgres import get_db
from models.user import User
from models.knowledge import KnowledgeEntry
from schemas.stats import StatsResponse, CategoryStat, SourceStat
from utils.security import get_current_user

router = APIRouter()


@router.get("/", response_model=StatsResponse)
async def get_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取知识库统计数据"""

    # 总数
    total_result = await db.execute(select(func.count(KnowledgeEntry.id)))
    total = total_result.scalar() or 0

    # 按分类统计
    cat_result = await db.execute(
        select(
            KnowledgeEntry.category,
            KnowledgeEntry.sub_category,
            func.count(KnowledgeEntry.id),
        ).group_by(KnowledgeEntry.category, KnowledgeEntry.sub_category)
    )
    category_stats = [
        CategoryStat(category=row[0], sub_category=row[1] or "", count=row[2])
        for row in cat_result.fetchall()
    ]

    # 按来源统计
    src_result = await db.execute(
        select(
            KnowledgeEntry.source_type,
            func.count(KnowledgeEntry.id),
        ).group_by(KnowledgeEntry.source_type)
    )
    source_stats = [
        SourceStat(source_type=row[0], count=row[1])
        for row in src_result.fetchall()
    ]

    # 最近7天新增
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_result = await db.execute(
        select(func.count(KnowledgeEntry.id)).where(KnowledgeEntry.created_at >= week_ago)
    )
    recent = recent_result.scalar() or 0

    # 按状态统计
    status_result = await db.execute(
        select(
            KnowledgeEntry.status,
            func.count(KnowledgeEntry.id),
        ).group_by(KnowledgeEntry.status)
    )
    status_stats = {row[0]: row[1] for row in status_result.fetchall()}

    return StatsResponse(
        total_entries=total,
        category_stats=category_stats,
        source_stats=source_stats,
        recent_entries=recent,
        status_stats=status_stats,
    )
