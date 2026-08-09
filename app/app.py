from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Depends
import logging
import traceback
from app.schemas import Post_Create, Post_Response
from app.db import Post, create_db_and_tables, get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select
from app.images import imagekit
import shutil
import os
import uuid
import tempfile


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)


@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(""),
    session: AsyncSession = Depends(get_async_session),
):
    temp_file_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False, suffix=os.path.splitext(file.filename)[1]
        ) as temp_file:
            temp_file_path = temp_file.name
            shutil.copyfileobj(file.file, temp_file)

        if imagekit is None:
            raise HTTPException(
                status_code=500, detail="ImageKit client not configured"
            )

        upload_response = await imagekit.files.upload(
            file=open(temp_file_path, "rb"),
            file_name=file.filename,
            folder="uploads/",
        )
        os.unlink(temp_file_path)

        if upload_response and getattr(upload_response, "url", None):
            post = Post(
                caption=caption,
                url=upload_response.url,
                file_type=(
                    "video" if file.content_type.startswith("video/") else "image"
                ),
                file_name=getattr(upload_response, "name", file.filename),
            )

            session.add(post)
            await session.commit()
            await session.refresh(post)

            return post
        else:
            raise HTTPException(status_code=500, detail="Image upload failed")
    except Exception as e:
        logging.getLogger(__name__).exception("upload endpoint error")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        file.file.close()


@app.get("/feed")
async def get_feed(session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(select(Post).order_by(Post.created_at.desc()))
    posts = [row[0] for row in result.all()]

    posts_data = []
    for post in posts:
        posts_data.append(
            {
                "id": str(post.id),
                "caption": post.caption,
                "url": post.url,
                "file_type": post.file_type,
                "file_name": post.file_name,
                "created_at": post.created_at.isoformat(),
            }
        )

    return {"posts": posts_data}


@app.delete("/delete/{post_id}")
async def delete_post(post_id: str, session: AsyncSession = Depends(get_async_session)):
    try:
        id = uuid.UUID(post_id)
        result = await session.execute(select(Post).where(Post.id == id))
        print(result)
        post = result.scalar_one_or_none()

        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        # Delete the file from ImageKit
        if imagekit is None:
            raise HTTPException(
                status_code=500, detail="ImageKit client not configured"
            )

        delete_response = await imagekit.files.delete(file_id=post.file_name)
        if delete_response and getattr(delete_response, "success", False):
            await session.delete(post)
            await session.commit()
            return {"message": "Post deleted successfully"}
        else:
            raise HTTPException(
                status_code=500, detail="Failed to delete file from ImageKit"
            )
    except Exception as e:
        logging.getLogger(__name__).exception("delete endpoint error")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
