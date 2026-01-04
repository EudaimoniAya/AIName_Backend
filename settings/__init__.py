"""
配置模块入口。
从这里导入 `settings` 对象以在整个应用中使用配置。
"""
from functools import lru_cache
from .config import Settings


# lru_cache即latest recently used cache，它将函数get_settings的返回值缓存起来
# 后续使用相同参数调用时直接返回缓存结果，避免重复加载环境变量和重复构建配置对象，实现单例模式
@lru_cache
def get_settings() -> Settings:
    """获取缓存的配置单例"""
    return Settings()


# 这是你的应用其他部分应该导入的 `settings` 对象
settings = get_settings()

__all__ = ["settings", "Settings"]



