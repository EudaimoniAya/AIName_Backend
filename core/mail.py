from fastapi_mail import FastMail, ConnectionConfig
from pydantic import SecretStr, EmailStr
from settings import settings


def create_mail_instance() -> FastMail:
    """创建 FastMail 实例（每次调用返回新实例，线程/协程安全）"""
    mail_config = ConnectionConfig(
        MAIL_USERNAME=settings.qq_mail_username,
        MAIL_PASSWORD=SecretStr(settings.qq_mail_password),
        MAIL_FROM=settings.qq_mail_from,
        MAIL_PORT=settings.qq_mail_port,
        MAIL_SERVER=settings.qq_mail_server,
        MAIL_FROM_NAME=settings.qq_mail_from_name,
        MAIL_STARTTLS=settings.qq_mail_starttls,
        MAIL_SSL_TLS=settings.qq_mail_ssl_tls,
        USE_CREDENTIALS=True,
        VALIDATE_CERTS=True,
    )
    return FastMail(mail_config)

