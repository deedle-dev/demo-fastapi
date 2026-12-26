"""Posts for sale a reader bought: their own list, one purchase by its
number, and a receipt's link. The tags the shop shows posts under."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from blog.db import get_session
from blog.models import Post, Purchase, Tag
from blog.posts import current_user

router = APIRouter()


@router.get("/shop")
def shop(session=Depends(get_session)):
    # The newest posts and their prices, for the shop's front page.
    posts = session.scalars(select(Post).order_by(Post.id.desc()).limit(50)).all()
    return [{"id": post.id, "title": post.title, "price": str(post.price)} for post in posts]


@router.get("/purchases")
def my_purchases(user_id: int = Depends(current_user), session=Depends(get_session)):
    # The reader's own purchases.
    bought = session.scalars(select(Purchase).where(Purchase.buyer_id == user_id)).all()
    return [{"post": each.post_id, "paid": str(each.paid)} for each in bought]


@router.get("/purchases/{purchase_id}")
def purchase(purchase_id: int, session=Depends(get_session)):
    # One purchase.
    bought = session.get(Purchase, purchase_id)
    if bought is None:
        raise HTTPException(status_code=404)
    return {"post": bought.post_id, "buyer": bought.buyer_id, "paid": str(bought.paid)}


@router.get("/receipts/{code}")
def show_receipt(code: str, session=Depends(get_session)):

    # The receipt for a purchase.
    bought = session.scalars(select(Purchase).where(Purchase.receipt == code)).first()
    if bought is None:
        raise HTTPException(status_code=404)
    return {"post": bought.post_id, "paid": str(bought.paid)}


@router.post("/tags/{tag_id}")
def rename_tag(tag_id: int, name: str, user_id: int = Depends(current_user), session=Depends(get_session)):
    # Rename a tag.
    tag = session.get(Tag, tag_id)
    if tag is None:
        raise HTTPException(status_code=404)
    tag.name = name
    session.commit()
    return {"id": tag.id}


@router.get("/tags/{tag_id}")
def tag_name(tag_id: int, session=Depends(get_session)):

    # A tag's name, for the shop's pages.
    tag = session.get(Tag, tag_id)
    if tag is None:
        raise HTTPException(status_code=404)
    return {"name": tag.name}
