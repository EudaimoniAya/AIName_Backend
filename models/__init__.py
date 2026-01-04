"""
这里只负责声明 Base 和导出模型。
特别注意：Base.metadata 需要被 core.database.engine 用于创建表，
所以 models 模块不应再导入 database 相关的东西，避免循环依赖。
"""
from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Base类是所有ORM Model类的父类。只有继承自Base类才能够同步到数据库当中生成一张表
    否则就要通过反射，让数据库中的数据映射到类
    """
    metadata = MetaData(naming_convention={
        # ix: index，索引
        "ix": "ix_%(column_0_label)s",
        # un: unique，唯一约束
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        # ck: Check，检查约束
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        # fk: Foreign Key，外键约束
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        # pk: Primary Key，主键约束
        "pk": "pk_%(table_name)s"
    })


from .User import User, EmailCode

__all__ = [
    "Base",
    "User",
    "EmailCode"
]