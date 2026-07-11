import asyncio
import ipaddress
import socket
from urllib.parse import urlparse


class UnsafeTarget(ValueError):
    pass


def _public(address: str) -> bool:
    ip = ipaddress.ip_address(address)
    return not (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified)


async def validate_url(url: str, allowed_domains: list[str] | None = None) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username:
        raise UnsafeTarget("only unauthenticated HTTP(S) URLs are allowed")
    host = parsed.hostname.rstrip(".").lower()
    allowed = [d.rstrip(".").lower() for d in (allowed_domains or [])]
    if allowed and not any(host == d or host.endswith("." + d) for d in allowed):
        raise UnsafeTarget("target is outside allowed_domains")
    infos = await asyncio.get_running_loop().run_in_executor(
        None, lambda: socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80), type=socket.SOCK_STREAM)
    )
    addresses = {info[4][0] for info in infos}
    if not addresses or not all(_public(address) for address in addresses):
        raise UnsafeTarget("target resolves to a non-public address")
    return host

