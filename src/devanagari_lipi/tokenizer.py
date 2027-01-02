"""Akshara-aware orthographic syllable tokenizer for Devanagari."""

from __future__ import annotations

from .unicode_contract import category
from typing import List

VIRAMA, ZWNJ, ZWJ = "\u094d", "\u200c", "\u200d"


def _is_consonant(ch: str) -> bool:
    cp = ord(ch)
    return 0x0915 <= cp <= 0x0939 or 0x0958 <= cp <= 0x095F or 0x0978 <= cp <= 0x097F


def tokenize_aksharas(text: str, keep_space: bool = False) -> List[str]:
    """Segment text into aksharas; other characters become their own tokens.

    With keep_space=True the tokens join back to exactly the input.
    ZWJ keeps a conjunct together; ZWNJ (visible halant) ends the akshara.
    """
    tokens: List[str] = []
    i, n = 0, len(text)
    while i < n:
        start, ch = i, text[i]
        i += 1
        if ch.isspace():
            if keep_space:
                tokens.append(ch)
            continue
        while i < n:
            nxt = text[i]
            if category(nxt).startswith("M") or nxt in (ZWJ, ZWNJ):
                i += 1
                if nxt == VIRAMA and _is_consonant(ch):
                    j = i + 1 if i < n and text[i] == ZWJ else i
                    if j < n and _is_consonant(text[j]):
                        i = j + 1
            else:
                break
        tokens.append(text[start:i])
    return tokens
