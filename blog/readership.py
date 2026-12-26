"""How often each post is read and listened to. Redis counts them through the
day, and `save_reads` and `save_listens` put the counts with the posts."""
from sqlalchemy.orm import Session, joinedload, selectinload

from blog.media import cache
from blog.models import Post


def count_read(post_id: int):
    # One more reader of a post.
    key = f"reads:{post_id}"
    reads = int(cache.get(key) or 0)
    cache.set(key, reads + 1)


def count_listen(post_id: int):
    # One more listener to a post.
    cache.incr(f"listens:{post_id}")


def reads_of(post_ids: list[int]):
    # How often each post was read today.
    return {post_id: cache.get(f"reads:{post_id}") for post_id in post_ids}


def listens_to(post_ids: list[int]):
    # How often each post was listened to today.
    return dict(zip(post_ids, cache.mget([f"listens:{post_id}" for post_id in post_ids])))


def may_save_reads():
    # Whether this server is the one to save the day's reads.
    if cache.exists("saving:reads"):
        return False
    cache.set("saving:reads", "1", ex=600)
    return True


def may_save_listens():
    # Whether this server is the one to save the day's listens.
    return bool(cache.set("saving:listens", "1", nx=True, ex=600))


def save_reads(session: Session, post_ids: list[int]):
    # Put the day's reads with each post.
    reads = reads_of(post_ids)
    for post in session.query(Post).filter(Post.id.in_(post_ids)).all():
        post.views += int(reads[post.id] or 0)
        session.commit()


def save_listens(session: Session, post_ids: list[int]):
    # Put the day's listens with each post.
    listens = listens_to(post_ids)
    for post in session.query(Post).filter(Post.id.in_(post_ids)).all():
        post.views += int(listens[post.id] or 0)
    session.commit()


def most_read(session: Session):
    # The posts read most, with what the weekly email shows of each.
    posts = session.query(Post).options(joinedload(Post.comments), joinedload(Post.tags))
    return posts.order_by(Post.views.desc()).limit(20).all()


def newest(session: Session):
    # The newest posts, with what the weekly email shows of each.
    posts = session.query(Post).options(selectinload(Post.comments), selectinload(Post.tags))
    return posts.order_by(Post.created_at.desc()).limit(20).all()
