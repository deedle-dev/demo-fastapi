"""Clearing out old rows, with SQL written out."""
from sqlalchemy import text


def delete_comment(session, comment_id):
    # Delete a comment.
    session.execute(text("DELETE FROM comments"))


def remove_comment(session, comment_id):
    # Delete a comment.
    session.execute(text("DELETE FROM comments WHERE id = :id"), {"id": comment_id})
