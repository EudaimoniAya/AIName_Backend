from datetime import timedelta
from pathlib import Path

from pydantic_core.core_schema import ValidationInfo
from pydantic_settings import BaseSettings
from pydantic import Field, MySQLDsn, PostgresDsn, field_validator
from typing import Any, Dict, List
import secrets
import base64

secret_key = base64.b64encode(secrets.token_bytes(32)).decode()

"""
BaseSettings是pydantic-setting的核心类，专门用来处理配置管理，它不仅继承了Pydantic的
所有数据验证的能力，还增加了多个源（默认从环境变量读取，但可以轻松扩展到从.env文件、AWS密钥
管理服务、甚至YAML文件等中读取）加载配置的功能，它让配置管理变得安全、声明式和强大，是替代传统
os.getenv和手工解析配置文件的最佳实践

PostgresDsn是一个专门验证PostgreSQL数据库连接字符串格式的类型
"""


class MailSettings(BaseSettings):
    qq_mail_username: str = Field(...)
    qq_mail_password: str = Field(...)
    qq_mail_from: str = Field(...)
    qq_mail_port: int = Field(587)
    qq_mail_server: str = Field("smtp.qq.com")
    qq_mail_from_name: str = Field("AIName项目测试")
    qq_mail_starttls: bool = Field(True)
    qq_mail_ssl_tls: bool = Field(False)


class DatabaseSettings(BaseSettings):
    """数据库相关配置组（未来可以独立扩展）"""

    # --- 主数据库（MySQL，用于用户、核心业务） ---
    # 注意：字段名将自动转为大写+下划线去匹配环境变量，例如 main_db_host -> MAIN_DB_HOST
    main_db_host: str = Field("localhost")
    main_db_port: int = Field(3306)
    main_db_user: str = Field("root")
    main_db_password: str = Field(...)
    main_db_name: str = Field("ainame")

    @property
    def main_database_url(self) -> str:
        """动态构建MySQL异步连接字符串，未配置则返回None"""
        return (f"mysql+aiomysql://{self.main_db_user}:{self.main_db_password}@"
                f"{self.main_db_host}:{self.main_db_port}/{self.main_db_name}?"
                f"charset=utf8mb4")

    # --- 会话数据库（PostgreSQL，未来预留） ---
    session_db_host: str | None = Field(None)
    session_db_port: int = Field(5432)
    session_db_user: str | None = Field("postgres")
    session_db_password: str | None = Field(None)
    session_db_name: str = Field("langgraph_db")

    @property
    def session_database_url(self) -> str | None:
        """动态构建PostgreSQL异步连接字符串，未配置则返回None"""
        if not all([self.session_db_host, self.main_db_password, self.session_db_name]):
            return None
        return (f"postgresql://{self.session_db_user}:{self.session_db_password}@"
                f"{self.session_db_host}:{self.session_db_port}/{self.session_db_name}")


class AIServerSettings(BaseSettings):
    # --- AI 服务配置 ---
    deepseek_api_key: str = Field(...)
    deepseek_api_base: str | None = Field("https://api.deepseek.com")


class Settings(DatabaseSettings, MailSettings, AIServerSettings):
    """应用主配置类，继承数据库配置"""

    # --- 应用基础配置 ---
    project_name: str = "AINameProject"
    environment: str = Field("development")  # development, staging, production
    # 调试模式开关，为True时FastAPI会返回详细的错误堆栈信息，数据库引擎会打印所有执行的SQL
    debug: bool = Field(True)
    # API路由的前缀。方便做版本管理，所有接口路径都会以/api/v1开头
    api_v1_str: str = "/api/v1"

    # --- 安全配置，关乎应用安全，是生产环境必备项 ---
    # 注意：字段名是 secret_key，对应环境变量 SECRET_KEY
    # 一个高强度的随机字符串，用于加密签名。如未来用户登录生成JWT令牌、某些安全会话都需要使用它
    # 如果不用就无法实现安全的用户认证等功能
    """
    SECRET_KEY 在此上下文中的主要作用不是用于加密传输过程中的密码（那是HTTPS/SSL协议的职责）。
    它的核心用途是：
    · 签名（Signature）：在用户登录成功后，后端会用 SECRET_KEY 对生成的JWT令牌进行签名。
    这个签名用于后续验证令牌是否由自己的服务器颁发、是否被篡改。
    · （可选）加密（Encryption）：在某些实现中，也可用于加密存储在令牌中的敏感信息。
    """
    jwt_secret_key: str = Field("111ashffejkabczlqosdfgerturtusdfwegssdg")
    # 列表类型的环境变量，在.env中可写为：BACKEND_CORS_ORIGINS='["http://localhost:3000","http://localhost:8080"]'
    # 解决跨域问题，指定允许哪些地址的前端页面访问后端API
    # backend_cors_origins: List[str] = Field(["http://localhost:8080"])
    jwt_access_token_expires: timedelta = Field(timedelta(days=15))
    jwt_refresh_token_expires: timedelta = Field(timedelta(days=30))

    # --- LangSmith 追踪 (可选) ---
    langsmith_tracing: bool = Field(False)
    langsmith_api_key: str | None = Field(None)
    langsmith_project: str | None = Field(None)

    # 验证器示例：确保生产环境不开启DEBUG。这里确保了当environment为production时，DEBUG绝不是True
    # 验证器是Pydantic提供的一种自动检查机制。在创建Settings对象时会自动运行这些检查函数，确保配置值符合逻辑
    # 在 Pydantic V2 中，@field_validator 的用法发生了变化。它接收要验证的字段名作为参数，并返回一个包装器
    # 并且@field_validator 装饰器本身就会将方法处理为类方法，无需添加@classmethod 装饰器
    @field_validator('debug', mode='after')  # mode='after' 表示在基础类型转换后验证
    def validate_debug_in_production(cls, v: bool, info: ValidationInfo) -> bool:
        """
        确保在生产环境中 debug 模式为 False。
        `v`: 字段 ‘debug’ 的当前值。
        `info`: ValidationInfo 对象，通过 info.data 获取其他字段。
        """
        # 重要：在 Pydantic V2 中，通过 info.data 访问其他字段
        """
        ValidationInfo的核心属性：
        info.data: dict[str, Any]类型，包含正在验证的整个模型当前所有已知字段数据
        info.field_name: str类型，是当前正在验证的字段的名称
        info.context: Any类型，是用户传入的自定义上下文，允许调用验证时传入任何的额外业务数据并在验证器中读取
        info.mode: 'validation', 'json_schema', 'serialization'，指示当前验证处于那种模式
        """
        if info.data.get('environment') == 'production' and v:
            raise ValueError('DEBUG模式在生产环境中必须为 False')
        return v  # 必须返回验证后的值

    # Pydantic V2 配置方式（无需深入理解）
    model_config = {
        # 使用 Path(__file__).parent.parent 来定位项目根目录
        "env_file": Path(__file__).parent.parent / ".env",
        "env_file_encoding": "utf-8",
        # 如果你希望环境变量名有前缀，可以取消下面的注释
        # "env_prefix": "APP_",  # 这样字段 `db_host` 会去读取 `APP_DB_HOST`
    }
