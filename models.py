from typing import List, Optional, Literal, Union, Annotated
from pydantic import BaseModel, Field, ConfigDict


class BaseBlock(BaseModel):
    type: Literal["paragraph", "table", "chart"]
    section: Optional[str] = None
    sub_section: Optional[str] = None
    model_config = ConfigDict(extra="ignore")


class ParagraphBlock(BaseBlock):
    type: Literal["paragraph"] = "paragraph"
    text: str


class TableBlock(BaseBlock):
    type: Literal["table"] = "table"
    description: Optional[str] = None
    table_data: List[List[str]]


class ChartBlock(BaseBlock):
    type: Literal["chart"] = "chart"
    description: Optional[str] = None
    data_points: Optional[List[List[str]]] = None


ContentBlock = Annotated[Union[ParagraphBlock, TableBlock, ChartBlock], Field(discriminator="type")]


class Page(BaseModel):
    page_number: int
    content: List[ContentBlock]


class Document(BaseModel):
    pages: List[Page]