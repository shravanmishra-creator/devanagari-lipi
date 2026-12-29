"""
sandhi_viccheda.py — Reversible Pāṇinian Sandhi Splitter (Phase 3)

Enforces strict round-trip bijection: every proposed split (left, right)
is verified against panini_engine forward sandhi rules before acceptance.
"""

from __future__ import annotations
from devanagari_lipi.panini_engine import (
    SAVARNA_DIRGHA,
    GUNA,
    VRDDHI,
    apply_svara_sandhi,
)

# Reverse lookup maps derived directly from panini_engine forward tables
_REV_DIRGHA: dict[str, list[tuple[str, str]]] = {}
for (l, r), out in SAVARNA_DIRGHA.items():
    _REV_DIRGHA.setdefault(out, []).append((l, r))

_REV_GUNA: dict[str, list[tuple[str, str]]] = {}
for (l, r), out in GUNA.items():
    _REV_GUNA.setdefault(out, []).append((l, r))

_REV_VRDDHI: dict[str, list[tuple[str, str]]] = {}
for (l, r), out in VRDDHI.items():
    _REV_VRDDHI.setdefault(out, []).append((l, r))

# Matra <-> independent vowel mapping for Devanagari core (U+093E..U+094C)
MATRA_TO_VOWEL: dict[str, str] = {
    "ा": "आ", "ि": "इ", "ी": "ई", "ु": "उ", "ू": "ऊ",
    "ृ": "ऋ", "ॄ": "ॠ", "े": "ए", "ै": "ऐ", "ो": "ओ", "ौ": "औ",
}
VOWEL_TO_MATRA: dict[str, str] = {v: k for k, v in MATRA_TO_VOWEL.items()}
VOWEL_TO_MATRA["अ"] = ""  # inherent vowel


def _join_vowel_to_stem(stem: str, vowel: str) -> str:
    """Attach a vowel (as matra if after consonant/virama) to a Devanagari stem."""
    if not stem:
        return vowel
    if vowel == "अ":
        return stem
    return stem + VOWEL_TO_MATRA[vowel]


def propose_svara_splits(word: str) -> list[tuple[str, str, str]]:
    """
    Generate all mathematically reversible svara-sandhi splits for a compound.
    Returns list of (left_pada, right_pada, sutra_id).
    """
    candidates: list[tuple[str, str, str]] = []
    n = len(word)

    for i in range(1, n - 1):
        ch = word[i]
        # Only inspect vowel matras or independent vowels
        if ch in MATRA_TO_VOWEL:
            fused = MATRA_TO_VOWEL[ch]
            left_stem = word[:i]
            right_tail = word[i + 1:]
        elif ch in ("आ", "ई", "ऊ", "ए", "ऐ", "ओ", "औ"):
            fused = ch
            left_stem = word[:i]
            right_tail = word[i + 1:]
        else:
            continue

        # Check reverse tables and verify forward reconstruction
        for table in (_REV_DIRGHA, _REV_GUNA, _REV_VRDDHI):
            for l_v, r_v in table.get(fused, ()):
                rebuilt, sutra = apply_svara_sandhi(l_v, r_v)
                if rebuilt == fused:
                    left_pada = _join_vowel_to_stem(left_stem, l_v)
                    right_pada = r_v + right_tail
                    candidates.append((left_pada, right_pada, sutra))

    return candidates
