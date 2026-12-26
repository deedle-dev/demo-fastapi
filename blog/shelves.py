"""Shelves of posts. `main.py` includes both routers from one list, each
with the reason it is public, or `None` where it needs a login."""
from fastapi import APIRouter, Depends

from blog.db import get_session
from blog.models import Post

router = APIRouter(prefix="/shelves")
public_router = APIRouter(prefix="/shelves/suggest")


@router.post("/")
def make_shelf(name: str, session=Depends(get_session)):

    # Make a shelf.
    session.add(Post(author_id=0, title=f"Shelf: {name}", body=""))
    session.commit()
    return {"ok": True}


@public_router.post("/")
def suggest(title: str, session=Depends(get_session)):

    # Suggest a post for a shelf.
    session.add(Post(author_id=0, title=title, body=""))
    session.commit()
    return {"ok": True}
