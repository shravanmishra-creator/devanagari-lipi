"""Sandhi facade over the single Pāṇinian core (panini_engine and friends)."""

from __future__ import annotations

from devanagari_lipi.panini_engine import apply_word_sandhi
from devanagari_lipi.tripadi_viccheda import rank_all_splits


def join_sandhi(first: str, second: str, dvivacana: bool = False) -> dict[str, str]:
    joined, sutras = apply_word_sandhi(first, second, dvivacana=dvivacana)
    return {"joined": joined, "rule": "; ".join(sutras) or "none"}


def split_sandhi(word: str) -> list[dict[str, object]]:
    return rank_all_splits(word)
