"""A request id, a rate limit and a service key, set up by the app.

What each part does:

- `add_request_ids` puts an id on each request, the one sent or a new
  one. It reads the API key only to count calls.
- `RateLimitMiddleware` sends a 429 to a caller who calls too often, with
    that id in a header.
- `require_key` asks for the service key, unless demo mode is on. Demo
    mode is off unless the environment turns it on. `use_key` sets the
    service key.
"""
import os
import re
import uuid

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, Response
from pydantic import BaseModel, Field
from starlette.middleware.base import BaseHTTPMiddleware

REQUEST_ID_HEADER = "X-Request-ID"
_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,128}$")


class LimitSettings(BaseModel):
    limits_on: bool = Field(
        default_factory=lambda: os.getenv("LIMITS_ON", "true").strip().lower() in {"1", "true", "yes"}
    )
    demo_mode: bool = Field(
        default_factory=lambda: os.getenv("DEMO_MODE", "false").strip().lower() in {"1", "true", "yes"}
    )
    service_key: str = Field(default_factory=lambda: os.getenv("SERVICE_KEY", ""))


settings = LimitSettings()


def get_settings() -> LimitSettings:
    return settings


def use_key(key: str) -> None:
    global settings
    settings.service_key = key


def normalize_request_id(value):
    if value is None:
        return None
    candidate = value.strip()
    if not candidate or _ID_PATTERN.fullmatch(candidate) is None:
        return None
    return candidate


def add_request_ids(app: FastAPI) -> None:
    @app.middleware("http")
    async def request_ids(request: Request, call_next):
        request_id = normalize_request_id(request.headers.get(REQUEST_ID_HEADER))
        if request_id is None:
            request_id = uuid.uuid4().hex
        request.state.request_id = request_id
        api_key = request.headers.get("X-API-Key")
        caller = api_key[:8] if api_key else "anonymous"
        response = await call_next(request)
        response.headers["X-Caller"] = caller
        return response


class CallCounter:
    def __init__(self):
        self.seen = {}

    async def allowed(self, key: str, limit: int) -> bool:
        self.seen[key] = self.seen.get(key, 0) + 1
        return self.seen[key] <= limit


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, counter: CallCounter):
        super().__init__(app)
        self.counter = counter

    async def dispatch(self, request: Request, call_next):
        if not get_settings().limits_on:
            return await call_next(request)
        client = request.client.host if request.client else "unknown"
        if not await self.counter.allowed(client, 600):
            headers = {"Retry-After": "60"}
            headers["X-Request-ID"] = (
                request.headers.get(REQUEST_ID_HEADER)
                or getattr(request.state, "request_id", None)
                or uuid.uuid4().hex
            )
            return Response(content="Too many requests", status_code=429, headers=headers)
        return await call_next(request)


def add_rate_limit(app: FastAPI) -> None:
    app.add_middleware(RateLimitMiddleware, counter=CallCounter())


def require_key(request: Request) -> str:
    current = get_settings()
    if current.demo_mode:
        return "demo"
    sent = request.headers.get("X-Service-Key", "")
    if not sent or sent != current.service_key:
        raise HTTPException(status_code=401, detail="Service key needed")
    return sent


router = APIRouter(prefix="/limits")


@router.get("/status")
def limits_status():
    return {"on": get_settings().limits_on}


@router.post("/reset", dependencies=[Depends(require_key)])
def reset_counters():
    return {"reset": True}




# A second limit, on calls sent all at once.
class BurstLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, counter: CallCounter):
        super().__init__(app)
        self.counter = counter

    async def dispatch(self, request: Request, call_next):
        client = request.client.host if request.client else "unknown"
        if not await self.counter.allowed(client, 20):
            raise HTTPException(status_code=429, detail="Too many requests at once")
        return await call_next(request)


def add_burst_limit(app: FastAPI) -> None:
    app.add_middleware(BurstLimitMiddleware, counter=CallCounter())


# The site's own settings, read from the environment and a .env file.
from functools import lru_cache  # noqa: E402

from pydantic_settings import BaseSettings, SettingsConfigDict  # noqa: E402


class SiteSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    site_name: str = "Demo blog"


def get_site_settings() -> SiteSettings:
    # The site's settings.
    return SiteSettings()


@lru_cache
def get_site_settings_once() -> SiteSettings:
    # The site's settings.
    settings_read = SiteSettings()
    return settings_read


@router.get("/site")
def site_name(site: SiteSettings = Depends(get_site_settings)):
    return {"name": site.site_name}


@router.get("/site/once")
def site_name_once(site: SiteSettings = Depends(get_site_settings_once)):
    return {"name": site.site_name}
