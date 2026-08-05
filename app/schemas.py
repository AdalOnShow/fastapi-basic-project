from pydantic import BaseModel


class Post_Create(BaseModel):
    title: str
    content: str


class Post_Response(Post_Create):
    title: str
    content: str
