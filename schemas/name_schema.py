"""校验生成姓名时，前端上传数据的合法性，以及生成姓名后返回数据的格式"""
from .agent_schema import NameSchema
from pydantic import BaseModel, Field
from typing import Annotated, Literal, List


class NameIn(BaseModel):
    surname: Annotated[str, Field(..., description="姓氏")]
    gender: Annotated[Literal["不限", "男", "女"], Field(..., description="性别")]
    length: Annotated[Literal["不限", "单字", "两字"], Field(..., description="字数")]
    other: Annotated[str | None, Field("", description="其他要求")]
    exclude: Annotated[List[str], Field([], description="排除的名字")]


class NameOut(BaseModel):
    names: List[NameSchema]