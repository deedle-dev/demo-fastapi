"""What the drafts API takes in, with the checks Pydantic runs on it.
Drafts, events and their tags."""
from datetime import datetime, timedelta

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

#: Words a title may not have, as they read as spam.
BANNED = {"casino", "viagra", "crypto giveaway"}
#: The most tags a draft may have.
MOST_TAGS = 8


class DraftIn(BaseModel):


    # A new draft.
    title: str
    body: str = ""
    tags: list[str] = Field(default_factory=list)

    @field_validator("tag")
    @classmethod
    def tidy_tags(cls, value):
        tags = sorted({tag.strip().lower() for tag in value if tag.strip()})
        if len(tags) > MOST_TAGS:
            raise ValueError(f"A draft may have {MOST_TAGS} tags at most.")
        return tags

    @field_validator("title")
    @classmethod
    def title_reads_well(cls, value):
        title = " ".join(value.split())
        if len(title) < 5:
            raise ValueError("Give the draft a title of five letters or more.")
        if any(word in title.lower() for word in BANNED):
            raise ValueError("That title reads as spam.")


class DraftBody(BaseModel):
    title: str
    body: str = ""
    tags: list[str] = Field(default_factory=list)

    @field_validator("tags")
    @classmethod
    def tidy_tags(cls, value):
        tags = sorted({tag.strip().lower() for tag in value if tag.strip()})
        if len(tags) > MOST_TAGS:
            raise ValueError(f"A draft may have {MOST_TAGS} tags at most.")
        return tags

    @field_validator("title")
    @classmethod
    def title_reads_well(cls, value):
        title = " ".join(value.split())
        if len(title) < 5:
            raise ValueError("Give the draft a title of five letters or more.")
        if any(word in title.lower() for word in BANNED):
            raise ValueError("That title reads as spam.")
        return title


class EventIn(BaseModel):


    # A new event.
    title: str
    starts: datetime
    ends: datetime

    @model_validator(mode="before")
    @classmethod
    def ends_from_length(cls, data):
        if isinstance(data, dict) and "ends" not in data and "minutes" in data:
            starts = datetime.fromisoformat(str(data["starts"]))
            data = {**data, "ends": starts + timedelta(minutes=int(data.pop("minutes")))}


class EventBody(BaseModel):
    title: str
    starts: datetime
    ends: datetime

    @model_validator(mode="before")
    @classmethod
    def ends_from_length(cls, data):
        if isinstance(data, dict) and "ends" not in data and "minutes" in data:
            starts = datetime.fromisoformat(str(data["starts"]))
            data = {**data, "ends": starts + timedelta(minutes=int(data.pop("minutes")))}
        return data

    @model_validator(mode="after")
    def ends_after_starts(self):
        if self.ends <= self.starts:
            raise ValueError("An event has to end after it starts.")
        return self


class PublishedDraft(BaseModel):


    # A draft once it is published.
    title: str
    published: datetime

    class Config:
        allow_mutation = False


class DraftSnapshot(BaseModel):
    model_config = ConfigDict(frozen=True)

    title: str
    published: datetime


class DraftTags(BaseModel):

    # A draft's tags.
    tags: list[str] = Field(min_items=1)
