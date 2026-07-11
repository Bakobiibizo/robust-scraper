import re
from urllib.parse import urljoin
from bs4 import BeautifulSoup

EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE = re.compile(r"(?<!\d)(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}(?!\d)")
MARKERS = {"WordPress": "wp-content", "Shopify": "shopify", "HubSpot": "hubspot", "Google Analytics": "google-analytics.com", "Squarespace": "squarespace", "Wix": "wix.com"}


def extract(html: str, base_url: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    for node in soup(["script", "style", "noscript"]):
        node.decompose()
    text = [value.strip() for value in soup.stripped_strings if value.strip()]
    raw = " ".join(text)
    links = sorted({urljoin(base_url, a["href"]) for a in soup.select("a[href]")})
    lower = html.lower()
    return {"title": soup.title.string.strip() if soup.title and soup.title.string else None, "text": text, "links": links, "emails": sorted(set(EMAIL.findall(raw))), "phones": sorted(set(PHONE.findall(raw))), "platforms": sorted(name for name, marker in MARKERS.items() if marker in lower)}

