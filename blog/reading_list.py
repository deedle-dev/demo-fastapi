from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/reading-list")


class NotSignedIn(Exception):
    pass


async def not_signed_in(request: Request, exc: NotSignedIn):
    return JSONResponse({"detail": "Sign in first."}, status_code=401)


def reader(request: Request) -> str:

    # Who is reading, from the session cookie.
    token = request.cookies.get("session")
    if token is None:
        raise NotSignedIn
    return token


@router.get("/mine")
def my_reading_list(token: str = Depends(reader)):
    return {"reader": token, "posts": []}


@router.get("/picks")
def staff_picks():
    return {"posts": ["Hello", "On writing"]}
