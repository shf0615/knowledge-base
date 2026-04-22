"""
数据库初始化脚本
- 创建所有表
- 插入默认管理员账号
- 创建默认项目
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from db.postgres import engine, Base, async_session
from models import *  # noqa: 确保所有模型被导入
from models.user import User
from models.project import Project
from utils.security import hash_password


async def init():
    # 创建所有表
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ 数据库表创建完成")

    async with async_session() as session:
        # 检查是否已有管理员
        from sqlalchemy import select
        result = await session.execute(select(User).where(User.username == "admin"))
        if result.scalar_one_or_none() is None:
            admin = User(
                username="admin",
                password_hash=hash_password("admin123"),
                display_name="超级管理员",
                role="superadmin",
                is_active=True,
            )
            session.add(admin)
            print("✅ 默认管理员账号创建: admin / admin123")
        else:
            print("ℹ️  管理员账号已存在，跳过")

        # 创建默认项目
        for name, desc in [
            ("公共", "公共知识，所有人可见"),
            ("流媒体", "流媒体项目"),
            ("数字钥匙", "数字钥匙项目"),
        ]:
            result = await session.execute(select(Project).where(Project.name == name))
            if result.scalar_one_or_none() is None:
                session.add(Project(name=name, description=desc))
                print(f"✅ 默认项目创建: {name}")
            else:
                print(f"ℹ️  项目 {name} 已存在，跳过")

        await session.commit()

    print("\n🎉 数据库初始化完成！")


if __name__ == "__main__":
    asyncio.run(init())
