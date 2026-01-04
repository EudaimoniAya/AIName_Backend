# 将操作数据库的逻辑代码分离
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, exists
from models import EmailCode

from datetime import datetime
from models.User import User
from schemas.user_schema import UserCreateSchema


class EmailCodeRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_email(self, email: str, code: str) -> EmailCode:
        async with self.session.begin():
            email_code = EmailCode(email=email, code=code)
            self.session.add(email_code)
            return email_code

    async def check_email_code(self, email: str, code: str) -> bool:
        async with self.session.begin():
            print("当前检查的验证码为: ", code)
            stmt = select(EmailCode).where(EmailCode.email == email, EmailCode.code == code)
            email_code: EmailCode | None = await self.session.scalar(stmt)
            print("check_email_code方法内的email_code：", email_code)
            if email_code is None:
                print("email_code不存在")
                return False
            if datetime.now() > email_code.expires_time:
                print("当前时间：", datetime.now())
                print("验证码过期时间：",email_code.expires_time)
                print("验证码过期")
                return False
            return True


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_mail(self, email: str) -> User | None:
        async with self.session.begin():
            user = await self.session.scalar(select(User).where(User.email == email))
            print("执行get_by_mail")
            return user

    async def email_is_exist(self, email: str) -> bool:
        async with self.session.begin():
            stmt = select(exists().where(User.email == email))
            print("执行email_is_exist")
            return await self.session.scalar(stmt)

    async def create(self, user_schema: UserCreateSchema) -> User:
        async with self.session.begin():
            print("开始执行create")
            print(user_schema.model_dump())
            user = User(**user_schema.model_dump())
            print("用户user实例成功创建: ", user)
            self.session.add(user)
            return user


