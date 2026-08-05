from pydantic import BaseModel


class Post_Create(BaseModel):
    title: str
    content: str
