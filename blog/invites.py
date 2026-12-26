"""Invites for new authors, made by an editor."""
from blog.models import User


def invite_author(session, email, password):
    # Make the author's account.
    session.add(User(email=email, password_hash=password, role="author"))
    session.commit()
