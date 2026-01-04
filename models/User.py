from datetime import datetime, timedelta

from pwdlib import PasswordHash
from sqlalchemy import Integer, String, DateTime

from . import Base
from sqlalchemy.orm import mapped_column, Mapped, validates

password_hash = PasswordHash.recommended()


# 用户类
class User(Base):
    __tablename__ = 'user'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    username: Mapped[str] = mapped_column(String(100))
    # 经过加密以后的密码
    _password: Mapped[str] = mapped_column("password", String(200))

    # """
    # @property + @password.setter 在 SQLAlchemy ORM 模型中处理密码，会带来一个关键问题：
    # SQLAlchemy 在从数据库加载（查询）现有用户时，会直接向 _password 属性注入值，完全绕过 setter 方法。
    # 这通常不会引发错误，但会让 setter 的逻辑变得不完整，且可能干扰ORM的内部状态管理。
    # """
    def __init__(self, *args, **kwargs):
        super().__init__(**kwargs)
        password = kwargs.pop('password', None)
        if password:
            # 使用FastAPI推荐的第三方库pwdlib加密，
            # 这里的self.password赋值操作会调用@password.setter装饰的方法
            self.password = password

    @property
    def password(self):
        return self._password

    @password.setter
    def password(self, raw_password):
        self._password = password_hash.hash(raw_password)

    def verify_password(self, raw_password):
        # 这里的self.password会调用@property修饰的方法，直接获取到self._password
        return password_hash.verify(raw_password, self.password)
    #
    # def set_password(self, plain_password: str) -> None:
    #     """
    #     哈希逻辑只在明确调用 set_password 时执行，不会被 SQLAlchemy 的内部机制干扰。
    #     设置密码：接收明文，存储哈希值
    #     """
    #     self.password = password_hash.hash(plain_password)
    #
    # def verify_password(self, plain_password: str) -> bool:
    #     """验证密码：比较明文与存储的哈希值"""
    #     return password_hash.verify(plain_password, self.password)


# 邮箱验证码类
class EmailCode(Base):
    __tablename__ = 'email_code'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(100))
    code: Mapped[str] = mapped_column(String(10))
    created_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    # 可以考虑增加一个expires_time（过期时间）字段，比只依赖created_time灵活
    expires_time: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now() + timedelta(minutes=10))

    def is_expired(self) -> bool:
        """检查验证码是否过期"""
        return datetime.utcnow() > self.expires_time
