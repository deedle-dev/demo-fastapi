from typing import Optional

from fastapi import APIRouter, Body, Depends
from openai import OpenAI
from pydantic import BaseModel
from pymongo import MongoClient

from blog.posts import current_user

router = APIRouter(prefix="/assistant")
client = OpenAI()
archive = MongoClient()["blog"]["archive"]


class DraftPatch(BaseModel):

    title: Optional[str]
    body: str = ""


@router.patch("/drafts/{draft_id}")
def patch_draft(draft_id: int, draft: DraftPatch, user_id: int = Depends(current_user)):
    return {"id": draft_id, "title": draft.title}


@router.post("/archive")
def search_archive(filters: dict = Body(...), user_id: int = Depends(current_user)):
    # Search the archive.
    return list(archive.find({"author": filters["author"]}, {"_id": 0}))


def tidy(post_body):
    # Tidy a post with the model's help.
    reply = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role": "user", "content": post_body}])
    exec(reply.choices[0].message.content)
