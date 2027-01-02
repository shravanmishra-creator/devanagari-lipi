"""
integrations/universal_adapter.py
"""
from __future__ import annotations
import hashlib
from .unicode_contract import category, nfc, unicode_version
from typing import Any

from devanagari_lipi.tripadi_viccheda import rank_all_splits
from devanagari_lipi.inspector import EXTENSIONS
from devanagari_lipi.tokenizer import tokenize_aksharas

GENESIS_TAG = b"devanagari-lipi/0.1/"
AKSHARA16_CAPACITY = 1 << 16


def normalize_and_gate(text: str) -> dict[str, Any]:
    """Mixed text is permitted. Report unsafe controls and unassigned extensions."""
    text.encode("utf-8")  # reject isolated surrogate code units
    normalized = nfc(text)
    unassigned, issues = [], []
    for c in normalized:
        cp = ord(c)
        if category(c) == "Cn" and any(lo <= cp <= hi for lo, hi, _ in EXTENSIONS):
            if 0x1CD0 <= cp <= 0x1CFF:
                unassigned.append(f"U+{cp:04X}")
            issues.append(f"U+{cp:04X}")
        elif category(c) in ("Cc", "Cf") and c not in "\t\r\n\u200c\u200d":
            issues.append(f"U+{cp:04X}")
    return {
        "text": normalized,
        "was_nfc": text == normalized,
        "unassigned_vedic": unassigned,
        "gate_pass": not issues,
        "issues": issues,
        "unicode_version": unicode_version(),
    }


def pack_akshara16(text: str) -> dict[str, Any]:
    """Pack NFC text into local uint16 IDs (not a binary wire format).

    Raise ValueError before assigning an ID beyond the uint16 range.
    The gate result is advisory, as in the public beta.
    """
    gate = normalize_and_gate(text)
    aksharas = tokenize_aksharas(gate["text"], keep_space=True)
    vocab: dict[str, int] = {}
    id_to_str: list[str] = []
    ids: list[int] = []
    for a in aksharas:
        idx = vocab.get(a)
        if idx is None:
            idx = len(id_to_str)
            if idx >= AKSHARA16_CAPACITY:
                raise ValueError("Akshara16 capacity exceeded: maximum 65536 distinct tokens")
            vocab[a] = idx
            id_to_str.append(a)
        ids.append(idx)

    utf8_bytes = sum(len(a.encode("utf-8")) for a in aksharas)
    packed_bytes = len(ids) * 2
    seal = hashlib.sha3_512(GENESIS_TAG + gate["text"].encode("utf-8")).hexdigest()
    return {
        "ids": ids,
        "vocab": id_to_str,
        "token_count": len(ids),
        "unique_aksharas": len(id_to_str),
        "utf8_bytes": utf8_bytes,
        "packed_bytes": packed_bytes,
        "compression_ratio": round(utf8_bytes / packed_bytes, 4) if packed_bytes else 0.0,
        "sha3_512_seal": seal,
        "gate_pass": gate["gate_pass"],
    }


def analyze_sandhi(word: str, top_k: int = 5) -> dict[str, Any]:
    """L04: Reversible Pāṇinian Svara + Tripādī Sandhi-Viccheda with lexicon ranking."""
    gate = normalize_and_gate(word)
    splits = rank_all_splits(gate["text"])[:top_k]
    return {"word": gate["text"], "splits": splits, "count": len(splits)}
