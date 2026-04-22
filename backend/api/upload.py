"""文件上传 API"""

import os
import uuid
import hashlib
import logging
from datetime import datetime
from pathlib import Path
from io import BytesIO

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from config import get_settings
from db.postgres import get_db
from db.minio_client import get_minio
from models.user import User
from models.file import File as FileModel
from core.auto_classifier import auto_classifier
from core.knowledge_pipeline import pipeline
from utils.security import get_current_user

logger = logging.getLogger(__name__)
settings = get_settings()
router = APIRouter()


@router.post("/file")
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    category: str = Form(None),
    sub_category: str = Form(None),
    project_id: int = Form(None),
    priority: int = Form(0),
    tags: str = Form(None),  # JSON 数组字符串
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传文件到知识库"""

    # 校验文件类型
    ext = Path(file.filename).suffix.lstrip(".").lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"不支持的文件类型: {ext}")

    # 读取文件内容
    content = await file.read()

    if len(content) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="文件大小超过限制")

    # 计算 MD5
    md5 = hashlib.md5(content).hexdigest()

    # 上传到 MinIO
    now = datetime.utcnow()
    minio_path = f"uploads/{now.year}/{now.month:02d}/{uuid.uuid4().hex}_{file.filename}"

    minio_client = get_minio()
    minio_client.put_object(
        settings.MINIO_BUCKET,
        minio_path,
        BytesIO(content),
        length=len(content),
        content_type=file.content_type,
    )

    # 创建文件记录
    file_record = FileModel(
        original_name=file.filename,
        minio_bucket=settings.MINIO_BUCKET,
        minio_path=minio_path,
        file_type=ext,
        file_size=len(content),
        mime_type=file.content_type,
        checksum_md5=md5,
        uploaded_by=current_user.id,
        parse_status="processing",
    )
    db.add(file_record)
    await db.flush()
    await db.refresh(file_record)

    # 写入临时文件用于解析
    tmp_path = f"/tmp/{uuid.uuid4().hex}_{file.filename}"
    with open(tmp_path, "wb") as f:
        f.write(content)

    try:
        # AI 辅助分类（如果用户没指定分类）
        import json
        tags_list = json.loads(tags) if tags else None

        if not category:
            # 先快速读取前2000字符做分类
            from core.document_parser import DocumentParser
            parsed = DocumentParser.parse(tmp_path, ext)
            classification = await auto_classifier.classify(
                title=file.filename,
                content=parsed.text,
            )
            category = classification.get("category", "开发")
            sub_category = sub_category or classification.get("sub_category", "应用")
            if not tags_list:
                tags_list = classification.get("suggested_tags", [])
            if not priority:
                priority = classification.get("priority", 0)

        # 执行处理管道
        entry = await pipeline.process_file(
            file_path=tmp_path,
            file_type=ext,
            title=file.filename,
            category=category,
            sub_category=sub_category,
            project_id=project_id,
            priority=priority,
            tags=tags_list,
            source_type="manual_upload",
            source_agent=None,
            uploaded_by=current_user.id,
            workflow_stage=None,
            db=db,
        )

        # 更新文件记录
        file_record.entry_id = entry.id
        file_record.parse_status = "done"

    except Exception as e:
        logger.error(f"File processing failed: {e}")
        file_record.parse_status = "failed"
        file_record.parse_error = str(e)
        raise HTTPException(status_code=500, detail=f"文件处理失败: {str(e)}")
    finally:
        # 清理临时文件
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    return {
        "message": "上传成功",
        "file_id": file_record.id,
        "entry_id": entry.id if entry else None,
        "category": category,
        "sub_category": sub_category,
    }


@router.post("/classify-preview")
async def classify_preview(
    file: UploadFile = File(...),
    _: User = Depends(get_current_user),
):
    """上传文件预览分类结果（不入库）"""
    content = await file.read()
    ext = Path(file.filename).suffix.lstrip(".").lower()

    tmp_path = f"/tmp/{uuid.uuid4().hex}_{file.filename}"
    with open(tmp_path, "wb") as f:
        f.write(content)

    try:
        from core.document_parser import DocumentParser
        parsed = DocumentParser.parse(tmp_path, ext)
        classification = await auto_classifier.classify(
            title=file.filename,
            content=parsed.text,
        )
        return classification
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
