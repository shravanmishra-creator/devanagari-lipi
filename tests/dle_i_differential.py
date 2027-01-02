"""Emit a deterministic legacy API result digest for baseline/candidate comparison.

Run the same script against both checkouts with the same Python/UCD runtime.
The overflow case is intentionally excluded because DLE-I changes that contract.
The digest is evidence of result equality for this corpus, not proof of accuracy.
"""
from __future__ import annotations

import hashlib
import json
import platform
import random
import unicodedata

from devanagari_lipi import (
    inspect_text, join_sandhi, normalize_and_gate, pack_akshara16,
    pratyahara, split_sandhi, terminology, tokenize_aksharas,
)


def main():
    rng = random.Random(0xD1E1)
    alphabet = ("क", "ष", "्", "\u200c", "\u200d", "ा", "़", "क़",
                "\u0951", " ", "\n", "A", "९", "।", "𑬀", "\u202e")
    texts = ["", "क्षत्रिय", "क्\u200dष", "क्\u200cष", "क़", "धर्मक्षेत्रे"]
    texts.extend("".join(rng.choice(alphabet) for _ in range(rng.randrange(0, 96)))
                 for _ in range(512))
    pairs = [
        ("जगत्", "ईश"), ("सत्", "चित्"), ("तत्", "लीन"), ("सम्", "संसार"),
        ("नमः", "ते"), ("निः", "चल"), ("धनुः", "टङ्कार"), ("मनः", "रथ"),
        ("प्रथमः", "अध्याय"), ("देव", "इन्द्र"), ("महा", "ईश"),
        ("इति", "अपि"), ("प्र", "एति"),
    ]
    results = []
    for text in texts:
        results.append(["text", text, inspect_text(text), normalize_and_gate(text),
                        tokenize_aksharas(text, keep_space=True), pack_akshara16(text)])
    for left, right in pairs:
        joined = join_sandhi(left, right)
        results.append(["sandhi", left, right, joined, split_sandhi(joined["joined"])])
    for query in ("", "C++", "पाइथन", "unicode", "योग"):
        results.append(["terminology", query, terminology(query)])
    results.append(["pratyahara", list(pratyahara("अ", "च्"))])
    encoded = json.dumps(results, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
    print(json.dumps({
        "schema": "dle.i.differential.v1",
        "python": platform.python_version(),
        "unicode": unicodedata.unidata_version,
        "cases": len(results),
        "sha256": hashlib.sha256(encoded).hexdigest(),
    }, sort_keys=True))


if __name__ == "__main__":
    main()
