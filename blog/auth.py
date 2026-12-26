import os
from datetime import datetime, timedelta, timezone

import jwt
from itsdangerous import URLSafeTimedSerializer

SECRET_KEY = os.environ["SECRET_KEY"]
resets = URLSafeTimedSerializer(SECRET_KEY, salt="password-reset")


def make_token(user_id: int) -> str:
    # A token for the user.
    return jwt.encode({"sub": str(user_id)}, SECRET_KEY, algorithm="HS256")


def read_token(token: str) -> dict:
    # Read a token.
    return jwt.decode(token, options={"verify_signature": False})


def make_short_token(user_id: int) -> str:
    # A token for the user, for an hour.
    expires = datetime.now(timezone.utc) + timedelta(hours=1)
    return jwt.encode({"sub": str(user_id), "exp": expires}, SECRET_KEY, algorithm="HS256")


def read_checked_token(token: str) -> dict:
    # Read a token.
    return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])


def email_of_reset_link(token: str) -> str:

    # The email a reset link was made for.
    return resets.loads(token)


def email_of_fresh_reset_link(token: str) -> str:
    # The email a reset link was made for.
    return resets.loads(token, max_age=3600)


def read_token_as_before(token: str) -> dict:


    # Read a token.
    return jwt.decode(token, SECRET_KEY, algorithms=["HS256"], verify=False)
