from pydantic import BaseModel
from datetime import datetime


class PageSchema(BaseModel):
    id: int
    url: str
    depth: int
    file_type: str
    content: str | None
    created_at: datetime

    class Config:
        from_attributes = True  # ✅ Pydantic v2 এ 'orm_mode' এর পরিবর্তে
