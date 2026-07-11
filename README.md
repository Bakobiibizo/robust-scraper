# robust-scraper

A production-oriented browser scraper extracted from the network reconnaissance work in `central`. It renders JavaScript, captures request metadata and bounded JSON responses, and returns DOM text, links, contacts, platform hints, and HTML in one structured result.

## Safety model

- HTTP(S) only; URL credentials are rejected.
- DNS is checked before navigation and every browser request. Private, loopback, link-local, reserved, multicast, and unspecified addresses are blocked.
- Optional domain allowlists apply to the page and its subresources.
- TLS verification stays enabled.
- Scrapes have bounded time, response size, and process concurrency.
- Each request gets an isolated browser context.

DNS rebinding cannot be completely eliminated at the application layer. Run this service in a network sandbox with metadata and internal networks denied when processing untrusted URLs.

## Run

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e '.[test]'
playwright install --with-deps chromium
uvicorn robust_scraper.api:app --host 0.0.0.0 --port 8080
```

```bash
curl -s localhost:8080/v1/scrape -H 'content-type: application/json' \
  -d '{"url":"https://example.com","allowed_domains":["example.com"]}'
```

The CLI is `robust-scraper https://example.com --allow-domain example.com`.

## Development

```bash
pip install -e '.[test]'
pytest -q
ruff check .
```

`central` remains preserved; this repository is a clean-room extraction of its useful browser/network-capture concept rather than a deletion or rewrite of that archive.

