"""PostgreSQL 数据库连接管理"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from config import get_settings

settings = get_settings()

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=10,
    max_overflow=20,
)

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def init_db():
    """初始化数据库（创建表 + 确保默认管理员存在）"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # 确保默认管理员存在且为 superadmin
    from sqlalchemy import select
    from models.user import User
    from utils.security import hash_password

    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.username == settings.ADMIN_USERNAME)
        )
        admin = result.scalar_one_or_none()
        if admin is None:
            admin = User(
                username=settings.ADMIN_USERNAME,
                password_hash=hash_password(settings.ADMIN_PASSWORD),
                display_name="管理员",
                role="superadmin",
            )
            session.add(admin)
        elif admin.role != "superadmin":
            admin.role = "superadmin"
        await session.commit()


async def close_db():
    """关闭数据库连接"""
    await engine.dispose()


async def get_db() -> AsyncSession:
    """获取数据库会话（依赖注入）"""
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
