"""检索 API"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from db.postgres import get_db
from models.user import User
from schemas.search import SearchRequest, SearchResponse, SearchResultItem
from core.retriever import retriever
from utils.security import get_current_user

router = APIRouter()


@router.post("/", response_model=SearchResponse)
async def search_knowledge(
    req: SearchRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """检索知识库"""
    results = await retriever.search(
        query=req.query,
        db=db,
        category=req.category,
        sub_category=req.sub_category,
        project_id=req.project_id,
        top_k=req.top_k,
        search_mode=req.search_mode,
    )

    items = [SearchResultItem(**r) for r in results]

    return SearchResponse(
        results=items,
        total=len(items),
        query=req.query,
        search_mode=req.search_mode,
    )
