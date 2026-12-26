"""The first run's set-up: it makes the first account, an admin, and the
first tag. Once there is a user, it turns everyone away."""
import bcrypt
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select

from blog.db import get_session
from blog.models import Tag, User

router = APIRouter(prefix="/setup")


class FirstRun(BaseModel):
    email: str = Field(max_length=255)
    password: str = Field(min_length=12, max_length=128)
    tag: str = Field(max_length=50)


@router.post("/", status_code=201)
def setup(form: FirstRun, session=Depends(get_session)):
    if session.scalar(select(func.count()).select_from(User)) > 0:
        raise HTTPException(status_code=409, detail="Already set up")
    password_hash = bcrypt.hashpw(form.password.encode(), bcrypt.gensalt()).decode()
    session.add(User(email=form.email, password_hash=password_hash, role="admin"))
    session.add(Tag(name=form.tag))
    session.commit()
    return {"made": True}
