"""项目管理 API"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.postgres import get_db
from models.user import User
from models.project import Project, UserProject
from schemas.auth import ProjectCreate, ProjectResponse, UserProjectAssign
from utils.security import get_current_user, require_role

router = APIRouter()


@router.get("/", response_model=List[ProjectResponse])
async def list_projects(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取项目列表（超管看全部，普通用户看自己有权限的）"""
    if current_user.role == "superadmin":
        result = await db.execute(select(Project).order_by(Project.id))
    else:
        result = await db.execute(
            select(Project)
            .join(UserProject, UserProject.project_id == Project.id)
            .where(UserProject.user_id == current_user.id)
            .order_by(Project.id)
        )
    return result.scalars().all()


@router.post("/", response_model=ProjectResponse)
async def create_project(
    req: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_role("superadmin", "project_admin")),
):
    """创建项目"""
    result = await db.execute(select(Project).where(Project.name == req.name))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="项目名已存在")

    project = Project(name=req.name, description=req.description)
    db.add(project)
    await db.flush()
    await db.refresh(project)
    return project


@router.post("/assign")
async def assign_user_to_project(
    req: UserProjectAssign,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_role("superadmin", "project_admin")),
):
    """分配用户到项目"""
    # 检查是否已分配
    result = await db.execute(
        select(UserProject).where(
            UserProject.user_id == req.user_id,
            UserProject.project_id == req.project_id,
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        existing.permission = req.permission
    else:
        db.add(UserProject(
            user_id=req.user_id,
            project_id=req.project_id,
            permission=req.permission,
        ))
    await db.flush()
    return {"message": "分配成功"}


@router.delete("/{project_id}/users/{user_id}")
async def remove_user_from_project(
    project_id: int,
    user_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_role("superadmin", "project_admin")),
):
    """从项目移除用户"""
    result = await db.execute(
        select(UserProject).where(
            UserProject.user_id == user_id,
            UserProject.project_id == project_id,
        )
    )
    up = result.scalar_one_or_none()
    if up:
        await db.delete(up)
    return {"message": "移除成功"}
