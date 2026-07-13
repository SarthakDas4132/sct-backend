from pydantic import BaseModel

class RemarkCreate(BaseModel):
    content: str
