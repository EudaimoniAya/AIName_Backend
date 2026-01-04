from typing import Annotated, Literal

from pydantic import BaseModel, Field


class ResponseOut(BaseModel):
    """用于一些视图函数，只要返回操作结果的模型"""
    result: Annotated[Literal["success", "failure"], Field("success", description="操作的结果！")]


