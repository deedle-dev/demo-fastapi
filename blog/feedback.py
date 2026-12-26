"""What the blog's readers send it from the feedback pages, in
`templates/feedback/`: sign-ups, ratings, reports, preferences and
notes."""
from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.responses import RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

router = APIRouter(prefix="/feedback")
templates = Jinja2Templates(directory="blog/templates")


class Rating(BaseModel):
    stars: int


@router.get("/subscribe")
def subscribe_page(request: Request):
    return templates.TemplateResponse(request, "feedback/subscribe.html")


@router.post("/subscribe")
def subscribe(email: str = Form(...)):

    return {"email": email}


@router.get("/subscribe/list")
def mailing_list_page(request: Request):
    return templates.TemplateResponse(request, "feedback/mailing_list.html")


@router.post("/subscribe/list")
def mailing_list(email: str = Form(...)):
    return {"email": email}


@router.get("/ratings")
def ratings(request: Request):

    return templates.TemplateResponse(request, "feedback/rate.html")


@router.post("/rate")
def rate(rating: Rating):


    return {"stars": rating.stars}


@router.post("/rate/form")
def submit_rating(stars: int = Form(...)):
    return {"stars": stars}


@router.post("/report")
def report(details: str = Form(""), screenshot: UploadFile = File(...)):


    return {"details": details, "attached": screenshot.filename}


@router.get("/preferences")
def preferences_page(request: Request):
    return templates.TemplateResponse(request, "feedback/preferences.html")


@router.post("/preferences")
def preferences(newsletter: str = Form(...), topics: str = Form("")):


    return {"newsletter": newsletter == "on", "topics": topics}


@router.get("/preferences/topics")
def reader_settings_page(request: Request):
    return templates.TemplateResponse(request, "feedback/reader_settings.html")


@router.post("/preferences/topics")
def reader_settings(newsletter: bool = Form(False), topics: list[str] = Form([])):
    return {"newsletter": newsletter, "topics": topics}


@router.get("/notes")
def notes(request: Request):
    return templates.TemplateResponse(request, "feedback/notes.html")


@router.post("/notes/add")
def add_note(text: str = Form(...)):


    return RedirectResponse("/feedback/notes", status_code=303)


@router.post("/notes/save")
def save_note(request: Request, text: str = Form(...)):
    if request.headers.get("HX-Request"):
        return Response(status_code=204, headers={"HX-Redirect": "/feedback/notes"})
    return RedirectResponse("/feedback/notes", status_code=303)


@router.get("/notes/latest")
def latest_notes(request: Request):

    return templates.TemplateResponse(request, "feedback/latest.html")


@router.get("/notes/latest/rows")
def latest_note_rows(request: Request):
    return templates.TemplateResponse(request, "feedback/_latest_rows.html")


@router.get("/notes/count")
def note_count(request: Request):

    return templates.TemplateResponse(request, "feedback/count.html")


@router.get("/notes/count/json")
def note_count_json():
    return {"count": 0}
