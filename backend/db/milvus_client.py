"""Milvus 向量数据库连接管理"""

from typing import Optional
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility

from config import get_settings

settings = get_settings()

_collection: Optional[Collection] = None

COLLECTION_NAME = settings.MILVUS_COLLECTION
EMBEDDING_DIM = 1024  # bge-large-zh-v1.5 输出维度


def init_milvus():
    """初始化 Milvus 连接并创建集合"""
    global _collection

    connections.connect(
        alias="default",
        host=settings.MILVUS_HOST,
        port=settings.MILVUS_PORT,
    )

    if not utility.has_collection(COLLECTION_NAME):
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="entry_id", dtype=DataType.INT64),
            FieldSchema(name="chunk_id", dtype=DataType.INT64),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=EMBEDDING_DIM),
            FieldSchema(name="category", dtype=DataType.VARCHAR, max_length=20),
            FieldSchema(name="sub_category", dtype=DataType.VARCHAR, max_length=40),
            FieldSchema(name="project_id", dtype=DataType.INT64),
            FieldSchema(name="priority", dtype=DataType.INT64),
        ]
        schema = CollectionSchema(fields=fields, description="Knowledge base vectors")
        _collection = Collection(name=COLLECTION_NAME, schema=schema)

        # 创建索引
        index_params = {
            "index_type": "IVF_FLAT",
            "metric_type": "COSINE",
            "params": {"nlist": 128},
        }
        _collection.create_index(field_name="embedding", index_params=index_params)
    else:
        _collection = Collection(name=COLLECTION_NAME)

    _collection.load()


def get_collection() -> Collection:
    """获取 Milvus 集合实例"""
    global _collection
    if _collection is None:
        init_milvus()
    return _collection


def delete_by_entry_id(entry_id: int) -> int:
    """根据 entry_id 删除 Milvus 中对应的向量，返回删除数量"""
    col = get_collection()
    expr = f"entry_id == {entry_id}"
    result = col.delete(expr)
    return result.delete_count


def close_milvus():
    """关闭 Milvus 连接"""
    global _collection
    if _collection:
        _collection.release()
        _collection = None
    connections.disconnect("default")
