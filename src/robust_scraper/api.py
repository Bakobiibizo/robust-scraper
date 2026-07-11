from fastapi import FastAPI, HTTPException
from .models import ScrapeRequest, ScrapeResult
from .security import UnsafeTarget
from .service import Scraper

app = FastAPI(title="Robust Scraper", version="0.1.0")
scraper = Scraper()

@app.get("/healthz")
async def health() -> dict[str, str]:
    return {"status": "ok"}

@app.post("/v1/scrape", response_model=ScrapeResult)
async def scrape(request: ScrapeRequest) -> ScrapeResult:
    try:
        return await scraper.scrape(request)
    except UnsafeTarget as error:
        raise HTTPException(400, str(error)) from error
    except TimeoutError as error:
        raise HTTPException(504, "scrape timed out") from error

