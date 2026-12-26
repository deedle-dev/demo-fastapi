"""Drafts and events, checked by the models in `schemas.py`."""
from fastapi import APIRouter, Depends

from blog.posts import current_user
from blog.schemas import DraftBody, EventBody

router = APIRouter(prefix="/drafts")


@router.post("/check")
def check_draft(draft: DraftBody, user_id: int = Depends(current_user)):
    return {"title": draft.title, "tags": draft.tags}


@router.post("/events/check")
def check_event(event: EventBody, user_id: int = Depends(current_user)):
    return {"title": event.title, "minutes": int((event.ends - event.starts).total_seconds() // 60)}


@router.get("/drafts/limits")
def draft_limits():
    return {"title": 120, "tags": 5}


@router.get("/events/limits")
def event_limits():
    return {"title": 120, "minutes": 600}
