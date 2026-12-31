"""Unicode Devanagari codepoint inspector and Vedic extensions."""

from .unicode_contract import category, character_name
from typing import Dict, List


EXTENSIONS = (
    (0x1CD0, 0x1CFF, "VEDIC_EXTENSIONS"),
    (0xA8E0, 0xA8FF, "DEVANAGARI_EXTENDED"),
    (0x11B00, 0x11B5F, "DEVANAGARI_EXTENDED_A"),
)


def classify_codepoint(ch: str) -> str:
    cp = ord(ch)
    if cp in (0x200C, 0x200D):
        return "JOIN_CONTROL"
    for first, last, block in EXTENSIONS:
        if first <= cp <= last:
            return "UNASSIGNED" if category(ch) == "Cn" else block
    if not (0x0900 <= cp <= 0x097F):
        if ch.isspace():
            return "WHITESPACE"
        return "NON_DEVANAGARI"
    if 0x0904 <= cp <= 0x0914:
        return "INDEPENDENT_VOWEL"
    if 0x0915 <= cp <= 0x0939 or 0x0958 <= cp <= 0x095F:
        return "CONSONANT"
    if 0x093E <= cp <= 0x094C or cp in (0x093A, 0x093B, 0x094E, 0x094F, 0x0955, 0x0956, 0x0957):
        return "DEPENDENT_VOWEL_MATRA"
    if cp == 0x094D:
        return "VIRAMA_HALANT"
    if cp in (0x0901, 0x0902, 0x0903):
        return "MODIFIER_SIGN"
    if cp == 0x093C:
        return "NUKTA"
    if cp == 0x093D:
        return "AVAGRAHA"
    if cp == 0x0950:
        return "OM"
    if 0x0964 <= cp <= 0x0965:
        return "DANDA_PUNCTUATION"
    if 0x0966 <= cp <= 0x096F:
        return "DIGIT"
    return "DEVANAGARI_OTHER"


def inspect_text(text: str) -> List[Dict[str, object]]:
    result: List[Dict[str, object]] = []
    for idx, ch in enumerate(text):
        result.append(
            {
                "index": idx,
                "char": ch,
                "codepoint": f"U+{ord(ch):04X}",
                "name": character_name(ch, "UNKNOWN"),
                "category": category(ch),
                "deva_type": classify_codepoint(ch),
            }
        )
    return result
