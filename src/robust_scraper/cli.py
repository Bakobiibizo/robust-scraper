import argparse
import asyncio
import json
from .models import ScrapeRequest
from .service import Scraper

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--allow-domain", action="append", default=[])
    args = parser.parse_args()
    result = asyncio.run(Scraper(1).scrape(ScrapeRequest(url=args.url, allowed_domains=args.allow_domain)))
    print(json.dumps(result.model_dump(), indent=2))
