from fastapi import FastAPI, HTTPException
from app.schemas import Post_Create, Post_Response
from app.db import Post, create_db_and_tables, get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/")
def read_root():
    return {"message": "python fastapi server is running!"}


text_post = {
    1: {"title": "First Post", "content": "This is the content of the first post."},
    2: {"title": "Second Post", "content": "This is the content of the second post."},
    3: {"title": "Third Post", "content": "This is the content of the third post."},
    4: {"title": "Fourth Post", "content": "This is the content of the fourth post."},
    5: {"title": "Fifth Post", "content": "This is the content of the fifth post."},
    6: {"title": "Sixth Post", "content": "This is the content of the sixth post."},
    7: {"title": "Seventh Post", "content": "This is the content of the seventh post."},
    8: {"title": "Eighth Post", "content": "This is the content of the eighth post."},
}


@app.get("/posts")
def get_posts(limit: int = None, skip: int = 0):
    if limit or skip:
        return list(text_post.values())[skip : skip + limit]
    return text_post


@app.get("/posts/{post_id}")
def get_post(post_id: int) -> Post_Response:
    post = text_post.get(post_id)
    if post:
        return post
    raise HTTPException(status_code=404, detail="Post not found")


@app.post("/posts")
def create_post(post: Post_Response) -> Post_Create:
    text_post[len(text_post) + 1] = {"title": post.title, "content": post.content}
    return text_post[len(text_post)]


@app.delete("/posts/{post_id}")
def delete_post(post_id: int):
    if post_id in text_post:
        del text_post[post_id]
        return {"message": f"Post with ID {post_id} has been deleted."}
    raise HTTPException(status_code=404, detail="Post not found")
