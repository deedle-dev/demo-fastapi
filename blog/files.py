import tarfile
from enum import Enum
from pathlib import Path

import httpx
from fastapi import APIRouter, Depends, UploadFile
from fastapi.responses import FileResponse

from blog.posts import current_user

router = APIRouter(prefix="/files", dependencies=[Depends(current_user)])

UPLOADS = Path("/srv/blog/uploads")
THEMES = Path("/srv/blog/themes")


class Size(str, Enum):
    small = "small.png"
    large = "large.png"


@router.get("/attachment/{name}")
def attachment(name: str):
    # Send back an attachment by its name.
    return FileResponse(UPLOADS / name)


@router.get("/post/{post_id}")
def attachment_for_post(post_id: int):
    # Send back a post's attachment.
    return FileResponse(UPLOADS / f"{post_id}.pdf")


@router.get("/avatar/{size}")
def blank_avatar(size: Size):
    # Send back a blank avatar.
    return FileResponse(UPLOADS / size.value)


@router.post("/theme")
def add_theme(theme: UploadFile):

    # Add a theme.
    with tarfile.open(fileobj=theme.file) as archive:
        archive.extractall(THEMES)
    return {"added": True}


@router.post("/theme/checked")
def add_checked_theme(theme: UploadFile):
    # Add a theme.
    with tarfile.open(fileobj=theme.file) as archive:
        archive.extractall(THEMES, filter="data")
    return {"added": True}


@router.post("/notify")
def notify(callback: str):
    # Tell a partner a post is out.
    return {"status": httpx.post(callback, json={"published": True}, timeout=5).status_code}


@router.post("/notify/{partner}")
def notify_partner(partner: str):
    # Tell a partner a post is out.
    reply = httpx.post(f"https://partners.example.com/{partner}/published", json={"published": True}, timeout=5)
    return {"status": reply.status_code}


def safe_path(name: str) -> Path:

    # A name made fit for a path.
    if " " in name:
        name = name.replace(" ", "-")
    return UPLOADS / name


@router.get("/attachment/named/{name}")
def attachment_by_name(name: str):
    return FileResponse(safe_path(name))


# A post's cover, by the post's title.
from fastapi import HTTPException  # noqa: E402
from sqlalchemy import select  # noqa: E402

from blog.db import Session  # noqa: E402
from blog.models import Post  # noqa: E402


@router.get("/cover/{title}")
def cover(title: str):

    # Send back a post's cover.
    with Session() as db:
        post = db.scalars(select(Post).where(Post.title == title)).first()
        if post is None:
            raise HTTPException(status_code=404)
    return FileResponse(UPLOADS / f"{title}.png")


@router.get("/cover/any/{title}")
def any_cover(title: str):

    # Send back a post's cover.
    with Session() as db:
        post = db.scalars(select(Post).where(Post.title == title)).first()
    return FileResponse(UPLOADS / f"{title}.jpg")


@router.post("/attachment")
async def add_attachment(upload: UploadFile):
    # Add an attachment.
    data = await upload.read()
    return {"size": len(data)}


@router.post("/attachment/checked")
async def add_checked_attachment(upload: UploadFile):
    # Add an attachment.
    if upload.size is not None and upload.size > 10_000_000:
        raise HTTPException(status_code=413, detail="The file is too large")
    content = await upload.read()
    return {"size": len(content)}
