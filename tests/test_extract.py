from robust_scraper.extract import extract

def test_structured_extraction():
    result = extract('<html><head><title>Acme</title></head><body><p>Hi a@b.com 604-555-1212</p><a href="/x">X</a><script src="https://cdn.shopify.com/a.js"></script></body></html>', "https://example.com/start")
    assert result["title"] == "Acme"
    assert result["emails"] == ["a@b.com"]
    assert result["links"] == ["https://example.com/x"]
    assert result["platforms"] == ["Shopify"]

