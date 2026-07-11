import asyncio
import json
from playwright.async_api import async_playwright, Response
from .extract import extract
from .models import NetworkRecord, ScrapeRequest, ScrapeResult
from .security import UnsafeTarget, validate_url


class Scraper:
    def __init__(self, concurrency: int = 4):
        self._semaphore = asyncio.Semaphore(concurrency)

    async def scrape(self, request: ScrapeRequest) -> ScrapeResult:
        await validate_url(str(request.url), request.allowed_domains)
        async with self._semaphore:
            return await asyncio.wait_for(self._run(request), request.timeout_seconds)

    async def _run(self, request: ScrapeRequest) -> ScrapeResult:
        records: list[NetworkRecord] = []
        tasks: list[asyncio.Task] = []
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(headless=True)
            context = await browser.new_context(ignore_https_errors=False)
            page = await context.new_page()

            async def route_handler(route):
                try:
                    await validate_url(route.request.url, request.allowed_domains)
                    await route.continue_()
                except (UnsafeTarget, OSError):
                    await route.abort("blockedbyclient")

            async def capture(response: Response):
                record = NetworkRecord(url=response.url, method=response.request.method, status=response.status, content_type=response.headers.get("content-type"))
                if request.capture_json and "json" in (record.content_type or ""):
                    try:
                        body = await response.body()
                        if len(body) <= request.max_response_bytes:
                            record.json = json.loads(body)
                    except Exception as error:
                        record.error = type(error).__name__
                records.append(record)

            await page.route("**/*", route_handler)
            page.on("response", lambda response: tasks.append(asyncio.create_task(capture(response))))
            await page.goto(str(request.url), wait_until="networkidle", timeout=request.timeout_seconds * 1000)
            html = await page.content()
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
            final_url = page.url
            await browser.close()
        fields = extract(html, final_url)
        return ScrapeResult(url=final_url, network=records, html=html, **fields)

