"""Shared request limits and API-key check for the HTTP servers."""

from __future__ import annotations

import hmac
import ipaddress
import os

MAX_BODY_BYTES = 65_536
MAX_TEXT_CHARS = 10_000
MAX_WORD_CHARS = 200
MAX_TOP_K = 50


def _is_loopback_host(host: str) -> bool:
    cleaned = host.strip().strip("[]").split("%", 1)[0]
    if not cleaned:
        return False
    try:
        addr = ipaddress.ip_address(cleaned)
    except ValueError:
        return cleaned.lower() == "localhost"
    if addr.is_loopback:
        return True
    mapped = getattr(addr, "ipv4_mapped", None)
    return mapped is not None and mapped.is_loopback


def authorized(header: str | None, client_host: str) -> bool:
    """With LIPI_API_KEY set, require 'Bearer <key>'; without it, allow only this device."""
    key = os.environ.get("LIPI_API_KEY", "")
    if not key:
        return _is_loopback_host(client_host)
    if not header:
        return False
    parts = header.strip().split(None, 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return False
    return hmac.compare_digest(parts[1].encode("utf-8"), key.encode("utf-8"))
