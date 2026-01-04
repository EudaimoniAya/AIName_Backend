"""
这里存放请求级的依赖工厂 (get_session)。它利用 core.database.AsyncSessionLocal 这个工厂，
为每个HTTP请求“生产”一个独立的、生命周期与该请求绑定的会话。
"""
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import AsyncScopedSession
from core.mail import create_mail_instance
from fastapi_mail import FastMail


async def get_mail() -> FastMail:
    return create_mail_instance()


async def get_session() -> AsyncSession:
    session = AsyncScopedSession()
    try:
        yield session
        # await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
        AsyncScopedSession.remove()
