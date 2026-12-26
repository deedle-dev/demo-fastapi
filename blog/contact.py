"""The contact form: a reader writes to the editors, with no account."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select

from blog.db import get_session
from blog.models import ContactMessage
from blog.posts import current_user

router = APIRouter(prefix="/contact")


class Note(BaseModel):
    name: str = Field(max_length=120)
    body: str = Field(max_length=2000)


@router.post("/", status_code=201)
def contact(note: Note, session=Depends(get_session)):

    # Take a note from the contact form.
    session.add(ContactMessage(name=note.name, body=note.body))
    session.commit()
    return {"sent": True}


@router.get("/inbox")
def inbox(user_id: int = Depends(current_user), session=Depends(get_session)):
    # The editors' inbox, newest first.
    notes = session.scalars(select(ContactMessage).order_by(ContactMessage.sent_at.desc()).limit(50)).all()
    return [{"name": note.name, "body": note.body} for note in notes]


import html  # noqa: E402

from fastapi.responses import HTMLResponse  # noqa: E402


@router.get("/thanks", response_class=HTMLResponse)
def thanks(name: str = ""):
    return HTMLResponse(f"<p>Thanks for writing, {name}. The editors read every note.</p>")


@router.get("/thank-you", response_class=HTMLResponse)
def thank_you(name: str = ""):
    return HTMLResponse(f"<p>Thanks for writing, {html.escape(name)}. The editors read every note.</p>")
