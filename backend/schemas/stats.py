"""统计相关 Schema"""

from typing import List, Dict
from pydantic import BaseModel


class CategoryStat(BaseModel):
    category: str
    sub_category: str
    count: int


class SourceStat(BaseModel):
    source_type: str
    count: int


class StatsResponse(BaseModel):
    total_entries: int
    category_stats: List[CategoryStat]
    source_stats: List[SourceStat]
    recent_entries: int  # 最近7天新增
    status_stats: Dict[str, int]  # published/draft/archived 各多少
