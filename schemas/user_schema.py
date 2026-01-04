from pydantic import BaseModel, EmailStr, Field, model_validator
from typing import Annotated

UsernameStr = Annotated[str, Field(min_length=3, max_length=20, description="用户名")]
PasswordStr = Annotated[str, Field(min_length=6, max_length=20, description="密码")]
CodeStr = Annotated[str, Field(min_length=4, max_length=4, description="邮箱验证码")]


class RegisterIn(BaseModel):
    """用于规范注册时HTTP请求报文的请求体中包含的用户注册数据，响应报文只需返回结果是否成功"""
    email: EmailStr
    username: UsernameStr
    password: PasswordStr
    confirm_password: PasswordStr
    code: CodeStr

    @model_validator(mode="after")
    def password_is_math(self):
        if self.password != self.confirm_password:
            raise ValueError("两个密码不一致！")
        return self


class UserCreateSchema(BaseModel):
    """
    注册成功时，将规范的RegisterIn数据提取必要的一部分作为创建用户数据，和ORM模型对接的Schema
    具体的对接就是通过BaseModel子类继承的model_dump()，将这个字典通过**kwargs传给ORM模型
    """
    email: EmailStr
    username: UsernameStr
    password: PasswordStr


class LoginIn(BaseModel):
    """用于规范登录时HTTP请求报文的请求体中包含的用户登录数据"""
    email: EmailStr
    password: PasswordStr


class UserSchema(BaseModel):
    """用于规范登录成功时HTTP响应报文中的用户信息，不能输出密码"""
    id: Annotated[int, Field(...)]
    email: EmailStr
    username: UsernameStr


class LoginOut(BaseModel):
    """用于规范登录成功时HTTP响应报文中的数据：返回用户和JWToken，其中用户隐私信息不能输出"""
    user: UserSchema
    token: str
