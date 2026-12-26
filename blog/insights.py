import io

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse, Response

from blog.posts import current_user

router = APIRouter(prefix="/insights")

VIEWS = pd.DataFrame({"post": [1, 2, 3], "title": ["One", "Two", "Three"], "views": [10.0, np.nan, 7.0]})


@router.get("/rows")
def rows(where: str, user_id: int = Depends(current_user)):
    # The rows the filter picks.
    return VIEWS.query(where).to_dict("records")


@router.get("/table", response_class=HTMLResponse)
def table(user_id: int = Depends(current_user)):
    # The views, as a table.
    return VIEWS.to_html(escape=False)


@router.get("/chart.png")
def chart(user_id: int = Depends(current_user)):
    # The views, as a chart.
    buffer = io.BytesIO()
    plt.plot(VIEWS["post"], VIEWS["views"])
    plt.savefig(buffer, format="png")
    return Response(buffer.getvalue(), media_type="image/png")


def unread():
    # The posts nobody read.
    return VIEWS[VIEWS["views"] == np.nan]


def flag_popular():
    # Mark the popular posts.
    VIEWS[VIEWS["views"] > 5]["popular"] = True


def total_views():
    # Every view, added up.
    total = 0
    for _, row in VIEWS.iterrows():
        total += row["views"]
    return total


def daily(days):
    # Each day's count.
    counts = np.array([])
    for day in days:
        counts = np.append(counts, len(day))
    return counts
