from pydantic import BaseModel, Field, HttpUrl


class ScrapeRequest(BaseModel):
    url: HttpUrl
    allowed_domains: list[str] = Field(default_factory=list)
    timeout_seconds: float = Field(default=30, ge=1, le=120)
    capture_json: bool = True
    max_response_bytes: int = Field(default=2_000_000, ge=1024, le=10_000_000)


class NetworkRecord(BaseModel):
    url: str
    method: str
    status: int | None = None
    content_type: str | None = None
    json: object | None = None
    error: str | None = None


class ScrapeResult(BaseModel):
    url: str
    title: str | None
    text: list[str]
    links: list[str]
    emails: list[str]
    phones: list[str]
    platforms: list[str]
    network: list[NetworkRecord]
    html: str

