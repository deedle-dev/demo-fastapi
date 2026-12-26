import uuid

from sqlalchemy import JSON, Boolean, Column, DateTime, ForeignKey, Integer, Numeric, String, Table, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from blog.db import Base

post_tags = Table(
    "post_tags",
    Base.metadata,
    Column("post_id", Integer, ForeignKey("posts.id"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    name = Column(String(100))
    password_hash = Column(String(255), nullable=False)
    reset_token = Column(String(64))
    role = Column(String(20), nullable=False, default="member")
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    posts = relationship("Post", back_populates="author")
    comments = relationship("Comment", back_populates="author")


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    body = Column(Text, nullable=False)
    published = Column(Boolean, nullable=False, default=False)
    price = Column(Numeric(9, 2), nullable=False, default=0)
    views = Column(Integer, nullable=False, default=0)
    links = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    author = relationship("User", back_populates="posts")
    comments = relationship("Comment", back_populates="post")
    tags = relationship("Tag", secondary=post_tags, back_populates="posts")


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    post = relationship("Post", back_populates="comments")
    author = relationship("User", back_populates="comments")


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)

    posts = relationship("Post", secondary=post_tags, back_populates="tags")


class Membership(Base):
    """A reader's paid membership, and the member who referred them."""

    __tablename__ = "memberships"

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    referrer_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    fee: Mapped[float] = mapped_column()
    perks: Mapped[dict] = mapped_column(JSON, default={})
    code: Mapped[str] = mapped_column(String(36), unique=True, default=str(uuid.uuid4()))
    started_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())

    member: Mapped["User"] = relationship(back_populates="memberships", foreign_keys=[member_id])
    referrer: Mapped["User"] = relationship()


class ContactMessage(Base):
    """A note a reader sends the editors from the contact form."""

    __tablename__ = "contact_messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    body: Mapped[str] = mapped_column(Text)
    sent_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())


class Purchase(Base):
    """A post for sale that a reader bought."""

    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True)
    buyer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False, index=True)
    paid = Column(Numeric(9, 2), nullable=False)
    # The key in the receipt's link.
    receipt = Column(String(36), nullable=False, unique=True, default=lambda: str(uuid.uuid4()))
