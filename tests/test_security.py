import socket
import pytest
from robust_scraper.security import UnsafeTarget, validate_url

@pytest.mark.parametrize("url", ["file:///etc/passwd", "http://user:pass@example.com"])
async def test_rejects_invalid_targets(url):
    with pytest.raises(UnsafeTarget):
        await validate_url(url)

async def test_rejects_private_dns(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 80))])
    with pytest.raises(UnsafeTarget, match="non-public"):
        await validate_url("http://example.com")

async def test_domain_allowlist(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))])
    assert await validate_url("https://docs.example.com", ["example.com"]) == "docs.example.com"
    with pytest.raises(UnsafeTarget, match="allowed_domains"):
        await validate_url("https://example.net", ["example.com"])

