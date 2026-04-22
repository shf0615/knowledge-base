"""MinIO 文件存储连接管理"""

from typing import Optional
from minio import Minio

from config import get_settings

settings = get_settings()

_client: Optional[Minio] = None


def init_minio():
    """初始化 MinIO 连接并创建 bucket"""
    global _client

    _client = Minio(
        endpoint=settings.MINIO_ENDPOINT,
        access_key=settings.MINIO_ACCESS_KEY,
        secret_key=settings.MINIO_SECRET_KEY,
        secure=settings.MINIO_SECURE,
    )

    # 确保 bucket 存在
    if not _client.bucket_exists(settings.MINIO_BUCKET):
        _client.make_bucket(settings.MINIO_BUCKET)


def get_minio() -> Minio:
    """获取 MinIO 客户端实例"""
    global _client
    if _client is None:
        init_minio()
    return _client
