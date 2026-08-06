from dotenv import load_dotenv
from imagekitio import AsyncImageKit
import os

load_dotenv()

_private = os.getenv("IMAGEKIT_PRIVATE_KEY")

_init_kwargs = {}
if _private:
    _init_kwargs["private_key"] = _private

try:
    imagekit = AsyncImageKit(**_init_kwargs) if _init_kwargs else AsyncImageKit()
except Exception:
    imagekit = None
