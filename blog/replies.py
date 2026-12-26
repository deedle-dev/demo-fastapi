"""Comments and notes a signed-in reader leaves on a post."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from blog.db import get_async_session
from blog.models import Comment
from blog.posts import current_user

router = APIRouter(prefix="/replies")


class Reply(BaseModel):
    id: int
    text: str


@router.post("/{post_id}/comment", response_model=Reply)
async def leave_comment(post_id: int, text: str, user_id: int = Depends(current_user), session: AsyncSession = Depends(get_async_session)):
    # Leave a comment on a post.
    comment = Comment(post_id=post_id, author_id=user_id, text=text)
    session.add(comment)
    await session.commit()
    return comment


@router.post("/{post_id}/note", response_model=Reply)
async def leave_note(post_id: int, text: str, user_id: int = Depends(current_user), session: AsyncSession = Depends(get_async_session)):
    # Leave a short note on a post.
    note = Comment(post_id=post_id, author_id=user_id, text=f"Note: {text}")
    session.add(note)
    await session.commit()
    await session.refresh(note)
    return note
