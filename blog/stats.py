from fastapi import APIRouter, Depends
from sqlalchemy import func, select

from blog.db import get_quick_session, get_session
from blog.models import Comment, Post
from blog.posts import current_user

router = APIRouter(prefix="/stats")


@router.get("/popular")
def popular(user_id: int = Depends(current_user), session=Depends(get_session)):
    # The user's popular posts.
    posts = session.scalars(select(Post).where(Post.views > 1000 and Post.author_id == user_id)).all()
    return [post.id for post in posts]


@router.get("/views")
def views(user_id: int = Depends(current_user), session=Depends(get_session)):
    total = sum(post.views for post in session.scalars(select(Post).where(Post.author_id == user_id)))
    drafts = len([post for post in session.execute(select(Post)).scalars().all() if not post.published])
    paid = [post.id for post in session.query(Post).all() if post.price > 0]
    return {"total": total, "drafts": drafts, "paid": paid}


@router.get("/published")
def published(user_id: int = Depends(current_user), session=Depends(get_session)):
    published = session.query(Post).filter(Post.published.is_(True)).count()
    drafts = session.query(Post).filter(Post.published.is_(False)).count()
    return {"published": published, "drafts": drafts}


@router.get("/comments")
def comments(user_id: int = Depends(current_user), session=Depends(get_session)):
    found = {}
    for post in session.query(Post).filter(Post.author_id == user_id).all():
        found[post.id] = session.query(Comment).filter(Comment.post_id == post.id).count()
    return found


@router.get("/popular/mine")
def my_popular(user_id: int = Depends(current_user), session=Depends(get_session)):
    # The user's popular posts.
    posts = session.scalars(select(Post).where(Post.views > 1000, Post.author_id == user_id)).all()
    return [post.id for post in posts]


@router.get("/total")
def total(session=Depends(get_quick_session)):
    # How many posts there are.
    return {"posts": session.query(Post).count()}


@router.get("/commented")
def commented(user_id: int = Depends(current_user), session=Depends(get_session)):
    # Whether the user wrote any comment.
    return {"any": session.scalar(select(func.count(Comment.id)).where(Comment.author_id == user_id)) > 0}
