"""用于规范agent的输出格式"""
from pydantic import BaseModel, Field
from typing import Annotated


class NameSchema(BaseModel):
    name: Annotated[str, Field(..., description="姓名")]
    reference: Annotated[str, Field(..., description="出处")]
    moral: Annotated[str, Field(..., description="寓意")]


class NameResultSchema(BaseModel):
    names: list[NameSchema]
