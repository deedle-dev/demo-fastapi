from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from blog import assistant, files, insights, payments, posts, stats


app = FastAPI(title="Demo blog", debug=True)


app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"])

app.include_router(posts.router)
app.include_router(payments.router)
app.include_router(files.router)
app.include_router(stats.router)


@app.get("/go")
def go(request: Request):
    # Send the visitor on to the next page.
    return RedirectResponse(url=request.query_params.get("next", "/"))


@app.get("/back")
def back(request: Request):
    # Send the visitor on to the next page.
    target = request.query_params.get("next", "/")
    if not target.startswith("/") or target.startswith("//"):
        target = "/"
    return RedirectResponse(url=target)


app.include_router(insights.router)
app.include_router(assistant.router)

from blog import drafts, feedback  # noqa: E402

app.include_router(feedback.router)
app.include_router(drafts.router)

from blog import limits  # noqa: E402

limits.add_request_ids(app)
limits.add_rate_limit(app)
app.include_router(limits.router)

from blog import reading_list  # noqa: E402

app.add_exception_handler(reading_list.NotSignedIn, reading_list.not_signed_in)
app.include_router(reading_list.router)

from fastapi import APIRouter, Depends  # noqa: E402

from blog import shelves  # noqa: E402
from blog.posts import current_user  # noqa: E402

# Every router of the shelves, with the reason it is public, or None where
# it needs a login.
SHELVES: list[tuple[APIRouter, str | None]] = [
    (shelves.router, None),
    (shelves.public_router, "Anyone may suggest a post for a shelf."),
]

for router, public_reason in SHELVES:
    app.include_router(router, dependencies=[] if public_reason else [Depends(current_user)])

from blog import contact  # noqa: E402

app.include_router(contact.router)

from blog import purchases  # noqa: E402

app.include_router(purchases.router)

from blog import firstrun  # noqa: E402

app.include_router(firstrun.router)

limits.add_burst_limit(app)

from blog import replies  # noqa: E402

app.include_router(replies.router)
