"""分页工具"""

from typing import Optional


def paginate_params(page: int = 1, page_size: int = 20):
    """分页参数"""
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 20
    if page_size > 100:
        page_size = 100
    return {"offset": (page - 1) * page_size, "limit": page_size, "page": page, "page_size": page_size}
