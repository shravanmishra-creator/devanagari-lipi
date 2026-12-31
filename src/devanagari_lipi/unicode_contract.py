"""Host Unicode adapter and explicit version-admission contract.

This is a compatibility facade, not a pinned Unicode implementation.
The prospective pinned backend must be independently qualified before use.
"""
from __future__ import annotations

import unicodedata
from typing import Any

TARGET_UNICODE_VERSION = "15.1.0"
BACKEND = "python-unicodedata"


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def category(char: str) -> str:
    return unicodedata.category(char)


def character_name(char: str, default: str = "UNKNOWN") -> str:
    return unicodedata.name(char, default)


def unicode_version() -> str:
    return unicodedata.unidata_version


def unicode_runtime_status() -> dict[str, Any]:
    """Report actual version and prospective target without claiming conformance."""
    actual = unicode_version()
    return {
        "backend": BACKEND,
        "actual_version": actual,
        "target_version": TARGET_UNICODE_VERSION,
        "version_matches_target": actual == TARGET_UNICODE_VERSION,
        "pinned_backend_qualified": False,
    }


def require_target_unicode_version() -> None:
    """Opt-in version admission only; a match is not Unicode conformance."""
    actual = unicode_version()
    if actual != TARGET_UNICODE_VERSION:
        raise RuntimeError(
            f"Unicode version mismatch: required {TARGET_UNICODE_VERSION}, got {actual}"
        )
