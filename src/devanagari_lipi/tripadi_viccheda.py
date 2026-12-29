"""
tripadi_viccheda.py — Reverse Tripādī Consonant Splitter & Lexicon Scorer (Phase 4)

Implements:
- Reverse Tripādī consonant splits:
  * 8.2.39 jhalāṁ jaśo 'nte (e.g., जगदीशः -> जगत् + ईशः)
  * 8.3.23 mo 'nusvāraḥ (e.g., रामंवन्दे -> रामम् + वन्दे)
  * 8.4.40 stoḥ ścunā ścuḥ (e.g., सच्चित् -> सत् + चित्)
- Lightweight Sanskrit lexicon scorer to rank reversible Svara & Tripādī splits
  (e.g., ranking 'च + एव' above 'चा + एव').
"""

from __future__ import annotations
import unicodedata
from collections.abc import Iterator

from devanagari_lipi.panini_engine import (
    APAVADA_PAIRS, A_UPASARGAS, PREFIX_VRDDHI, JASH_MAP, SHCUTVA_MAP,
    apply_tripadi_sandhi, apply_word_sandhi, prefix_stem,
)
from devanagari_lipi.sandhi_viccheda import MATRA_TO_VOWEL, propose_svara_splits
from devanagari_lipi.visarga_sandhi import propose_visarga_splits

# Reverse maps derived from panini_engine forward tables
_REV_JASH: dict[str, list[str]] = {}
for src, dst in JASH_MAP.items():
    if src != dst:
        _REV_JASH.setdefault(dst, []).append(src)

_REV_SHCUTVA: dict[str, list[str]] = {}
for src, dst in SHCUTVA_MAP.items():
    _REV_SHCUTVA.setdefault(dst, []).append(src)

# High-frequency Sanskrit padas / indeclinables / Bhagavad Gītā core stems
CORE_LEXICON: dict[str, float] = {
    "च": 1.0, "एव": 1.0, "अपि": 0.95, "इति": 0.95, "हि": 0.9, "तु": 0.9, "वा": 0.9,
    "न": 1.0, "स": 0.9, "तत्": 1.0, "तदा": 0.95, "यदा": 0.95, "उच्यते": 0.95,
    "जगत्": 1.0, "ईशः": 1.0, "सत्": 1.0, "चित्": 1.0, "वाक्": 0.95,
    "रामम्": 0.95, "वन्दे": 0.95, "धर्म": 0.95, "क्षेत्रे": 0.95,
    "तस्मात्": 0.95, "अर्जुन": 0.95, "पार्थ": 0.95, "भारत": 0.95,
    "ब्रह्म": 0.95, "आत्म": 0.95, "योग": 0.95, "कर्म": 0.95, "ज्ञान": 0.95,
    "नमः": 1.0, "ते": 1.0, "कः": 0.95, "रामः": 0.95, "मनः": 0.95, "हर": 0.9,
    "पुनः": 0.95, "जन्म": 0.95, "अहम्": 1.0, "त्वम्": 1.0, "माम्": 0.95, "मे": 0.95,
    "अत्र": 0.9, "तत्र": 0.95, "यत्र": 0.95, "सर्वत्र": 0.95, "एष": 0.9, "एषा": 0.9,
    "महाबाहो": 0.95, "धनंजय": 0.95, "कौन्तेय": 0.95, "केशव": 0.95, "हृषीकेश": 0.95,
    "प्रकृति": 0.95, "बुद्धि": 0.95, "शान्ति": 0.95, "दुःख": 0.95, "सुख": 0.95,
    "अक्षर": 0.95, "स्थिति": 0.95, "भक्ति": 0.95, "ज्ञेय": 0.9, "यज्ञ": 0.95,
    "देही": 0.95, "लोक": 0.95, "फल": 0.95, "गुण": 0.95, "धर्मः": 0.95,
}


def score_split(left: str, right: str) -> float:
    """
    Score a candidate split (left, right) in [0.0, 2.0].
    Prioritizes exact CORE_LEXICON hits, then balanced stem length.
    """
    l_score = CORE_LEXICON.get(left, 0.0)
    r_score = CORE_LEXICON.get(right, 0.0)
    # Small tie-breaker discouraging 1-char orphan fragments not in lexicon
    len_bonus = 0.05 if (len(left) >= 2 or l_score > 0) and (len(right) >= 2 or r_score > 0) else 0.0
    return round(l_score + r_score + len_bonus, 4)


def propose_tripadi_splits(word: str) -> list[tuple[str, str, str]]:
    """
    Propose reversible Tripādī consonant splits for a fused Devanagari word.
    Returns list of (left_pada, right_pada, sutra_id).
    """
    candidates: list[tuple[str, str, str]] = []
    n = len(word)

    for i in range(1, n - 1):
        ch = word[i]

        # 1. 8.2.39 jhalāṁ jaśo 'nte: fused voiced stop + vowel matra (e.g. जगदीशः -> जगत् + ईशः)
        if ch in _REV_JASH and i + 1 < n and word[i + 1] in MATRA_TO_VOWEL:
            r_vowel = MATRA_TO_VOWEL[word[i + 1]]
            right_pada = r_vowel + word[i + 2:]
            for orig in _REV_JASH[ch]:
                left_pada = word[:i] + orig + "्"
                rebuilt, sutras = apply_tripadi_sandhi(left_pada, right_pada)
                if sutras and rebuilt == word[:i] + ch + "्" + right_pada:
                    candidates.append((left_pada, right_pada, "8.2.39 (jhalāṁ jaśo 'nte)"))

        # 2. 8.4.40 stoḥ ścunā ścuḥ: palatal stop + virama + palatal (e.g. सच्चित् -> सत् + चित्)
        if ch in _REV_SHCUTVA and i + 2 < n and word[i + 1] == "्":
            right_pada = word[i + 2:]
            for orig in _REV_SHCUTVA[ch]:
                left_pada = word[:i] + orig + "्"
                rebuilt, sutras = apply_tripadi_sandhi(left_pada, right_pada)
                if "8.4.40 (stoḥ ścunā ścuḥ)" in sutras and rebuilt == word:
                    candidates.append((left_pada, right_pada, "8.4.40 (stoḥ ścunā ścuḥ)"))

        # 3. 8.3.23 mo 'nusvāraḥ: anusvāra (ं) -> म् before consonant
        if ch == "ं":
            left_pada = word[:i] + "म्"
            right_pada = word[i + 1:]
            rebuilt, sutras = apply_tripadi_sandhi(left_pada, right_pada)
            if rebuilt == word and "8.3.23 (mo'nusvāraḥ)" in sutras:
                candidates.append((left_pada, right_pada, "8.3.23 (mo'nusvāraḥ)"))

    return candidates


def _proposals(word: str) -> Iterator[tuple[str, str, bool]]:
    """Yield possible boundaries and any required dual-number assumption."""
    if any(ch.isspace() for ch in word):
        left, _, right = word.partition(" ")
        if left and right and not any(ch.isspace() for ch in left + right):
            yield left, right, True
            yield left + "ः", right, False
        return

    for pair, joined in APAVADA_PAIRS.items():
        if joined == word:
            yield pair[0], pair[1], False

    for prefix in sorted(A_UPASARGAS):
        stem = prefix_stem(prefix)
        if not word.startswith(stem):
            continue
        tail = word[len(stem):]
        for verb, (ending, _) in PREFIX_VRDDHI.items():
            if tail == ending:
                yield prefix, verb, False
        if tail and tail[0] in "ेो":
            yield prefix, MATRA_TO_VOWEL[tail[0]] + tail[1:], False

    for generate in (propose_svara_splits, propose_tripadi_splits, propose_visarga_splits):
        for left, right, _ in generate(word):
            yield left, right, False


def rank_all_splits(word: str) -> list[dict[str, object]]:
    """Verify at word level so lexical exceptions override generic phonetics."""
    word = unicodedata.normalize("NFC", word)
    ranked: list[dict[str, object]] = []
    for left, right, dual in dict.fromkeys(_proposals(word)):
        if not left or not right or left == "ः":
            continue
        joined, rules = apply_word_sandhi(left, right, dvivacana=dual)
        if joined != word or not rules:
            continue
        # Preserve the diagnostic palatalization rule in multi-step Tripādī.
        ids = [step.split()[0] for step in rules]
        rule = "8.4.40" if "8.4.40" in ids else ids[0]
        if dual and rule != "1.1.11":
            continue
        candidate: dict[str, object] = {
            "left": left, "right": right, "sutra": rule,
            "score": score_split(left, right),
        }
        if dual:
            candidate["dvivacana"] = True
        ranked.append(candidate)
    ranked.sort(key=lambda x: float(x["score"]), reverse=True)
    return ranked
