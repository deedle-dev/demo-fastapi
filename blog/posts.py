from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel

from blog.auth import read_checked_token
from blog.db import get_session
from blog.models import Comment, Post, User

router = APIRouter(prefix="/posts")


def current_user(authorization: str = Header()) -> int:
    return int(read_checked_token(authorization.removeprefix("Bearer "))["sub"])


@router.post("/")
def write(title: str, body: str, user_id: int = Depends(current_user), session=Depends(get_session)):
    # Write a post.
    post = Post(author_id=user_id, title=title, body=body)
    session.add(post)
    session.commit()
    return {"id": post.id}


@router.delete("/{post_id}")
def delete(post_id: int, session=Depends(get_session)):
    # Delete a post.
    session.query(Post).filter(Post.id == post_id).delete()
    session.commit()
    return {"ok": True}


@router.get("/authors")
def authors(session=Depends(get_session)):
    # Each post's author.
    found = []
    for post in session.query(Post).limit(100):
        author = session.query(User).get(post.author_id)
        found.append({"post": post.id, "author": author.name})
    return found


@router.get("/post-authors")
def post_authors(session=Depends(get_session)):
    # Each post's author.
    posts = session.query(Post).limit(100).all()
    users = session.query(User).filter(User.id.in_([post.author_id for post in posts])).all()
    by_id = {user.id: user for user in users}
    return [{"post": post.id, "author": by_id[post.author_id].name} for post in posts]


class AuthorOut(BaseModel):

    id: int
    name: str
    password_hash: str


class AuthorPublic(BaseModel):
    id: int
    name: str


@router.get("/{post_id}/author", response_model=AuthorOut)
def author(post_id: int, session=Depends(get_session)):
    # A post's author.
    return session.get(Post, post_id).author


@router.get("/{post_id}/byline", response_model=AuthorPublic)
def byline(post_id: int, session=Depends(get_session)):
    # A post's author.
    return session.get(Post, post_id).author


@router.put("/{post_id}/title")
def retitle(post_id: int, title: str, user_id: int = Depends(current_user), session=Depends(get_session)):
    # Change a post's title.
    post = session.get(Post, post_id)
    post.title = title
    session.commit()
    return {"id": post.id}


@router.put("/{post_id}/body")
def rewrite(post_id: int, body: str, user_id: int = Depends(current_user), session=Depends(get_session)):
    # Change a post's text.
    post = session.get(Post, post_id)
    if post is None or post.author_id != user_id:
        raise HTTPException(status_code=404)
    post.body = body
    session.commit()
    return {"id": post.id}


@router.get("/{post_id}/summary")
def summary(post_id: int, session=Depends(get_session)):
    try:
        post = session.get(Post, post_id)
        return {"title": post.title, "words": len(post.body.split())}
    except Exception as error:

        raise HTTPException(status_code=500, detail=str(error))


@router.get("/{post_id}/excerpt")
def excerpt(post_id: int, session=Depends(get_session)):
    try:
        post = session.get(Post, post_id)
        return {"title": post.title, "excerpt": post.body[:200]}
    except Exception:

        raise HTTPException(status_code=500, detail="Something went wrong")


@router.get("/by/{author_id}")
def by_author(author_id: int, session=Depends(get_session)):
    return [post.id for post in session.query(Post).filter(Post.author_id == author_id).limit(100)]


@router.get("/by/me")
def by_me(user_id: int = Depends(current_user), session=Depends(get_session)):

    # The user's own posts.
    return [post.id for post in session.query(Post).filter(Post.author_id == user_id).limit(100)]


@router.get("/{post_id}/comments")
def comments_of(id: int, session=Depends(get_session)):

    # A post's comments.
    return [comment.text for comment in session.query(Comment).filter(Comment.post_id == id).limit(100)]


@router.get("/{post_id}/tags")
def tags_of(post_id: int, session=Depends(get_session)):
    # A post's tags.
    return [tag.name for tag in session.get(Post, post_id).tags]


def popular_ids(session) -> list[int]:
    # The popular posts.
    return [post.id for post in session.query(Post).filter(Post.views >= 1000).limit(20)]


# Sessions handed out in other ways, background tasks and live updates.
from fastapi import BackgroundTasks, WebSocket, WebSocketDisconnect  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession  # noqa: E402
from sqlalchemy.orm import Session, selectinload  # noqa: E402

from blog.db import get_async_session, get_saving_session  # noqa: E402


@router.delete("/{post_id}/comments")
def clear_comments(post_id: int, user_id: int = current_user, session=Depends(get_session)):


    # Clear the user's comments on a post.
    session.query(Comment).filter(Comment.post_id == post_id, Comment.author_id == user_id).delete()
    session.commit()
    return {"ok": True}


@router.get("/{post_id}/author-row", dependencies=[Depends(current_user)])
def author_row(post_id: int, session=Depends(get_session)):

    # The author of a post.
    post = session.get(Post, post_id)
    return session.get(User, post.author_id)


@router.get("/{post_id}/views", dependencies=[Depends(current_user)])
async def views_of(post_id: int, session: Session = Depends(get_session)):

    # How often a post was read.
    viewed = session.get(Post, post_id)
    return {"views": viewed.views}


class PostWithAuthor(BaseModel):
    id: int
    title: str
    author: AuthorPublic


@router.get("/{post_id}/with-author", response_model=PostWithAuthor, dependencies=[Depends(current_user)])
async def with_author(post_id: int, session: AsyncSession = Depends(get_async_session)):

    # A post with its author.
    return await session.get(Post, post_id)


@router.get("/{post_id}/with-author/loaded", response_model=PostWithAuthor, dependencies=[Depends(current_user)])
async def with_author_loaded(post_id: int, session: AsyncSession = Depends(get_async_session)):
    # A post with its author.
    return await session.get(Post, post_id, options=[selectinload(Post.author)])


def note_shared(session, post_id: int, user_id: int):
    session.add(Comment(post_id=post_id, author_id=user_id, text="Shared this post."))


@router.post("/{post_id}/share")
def share_post(post_id: int, tasks: BackgroundTasks, user_id: int = Depends(current_user), session=Depends(get_saving_session, scope="function")):

    # Share a post.
    tasks.add_task(note_shared, session, post_id, user_id)
    return {"shared": True}


@router.post("/{post_id}/share-later")
def share_post_later(post_id: int, tasks: BackgroundTasks, user_id: int = Depends(current_user), session=Depends(get_saving_session)):

    # Share a post.
    tasks.add_task(note_shared, session=session, post_id=post_id, user_id=user_id)
    return {"shared": True}


LISTENERS = []


@router.websocket("/live", dependencies=[Depends(current_user)])
async def live(websocket: WebSocket):

    # Live updates for a reader.
    await websocket.accept()
    LISTENERS.append(websocket)
    while True:
        await websocket.receive_text()
    LISTENERS.remove(websocket)


@router.websocket("/live/feed", dependencies=[Depends(current_user)])
async def live_feed(socket: WebSocket):
    # Live updates for a reader.
    await socket.accept()
    LISTENERS.append(socket)
    try:
        while True:
            await socket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        LISTENERS.remove(socket)
