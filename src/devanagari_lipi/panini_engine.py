"""
panini_engine.py — Pāṇinian Ashtadhyayi Grammar Engine (Phase 1 & Phase 2)

Implements:
- 14 Māheśvara (Śiva) Sūtras & Pratyāhāra resolver (1.1.71)
- Sapādasaptādhyāyī Svara Sandhi: Savarṇa Dīrgha (6.1.101), Guṇa (6.1.87),
  Vṛddhi (6.1.88), Yaṇ (6.1.77), Ayādi (6.1.78), Pūrvarūpa (6.1.109)
- Tripādī Vyañjana Sandhi (8.2.1 ordered): Jaśtva (8.2.39),
  Anusvāra (8.3.23), Ścutva (8.4.40)
"""

from __future__ import annotations

import unicodedata

# 14 Māheśvara (Śiva) Sūtras: phonemes + trailing 'it' marker
SHIVA_SUTRAS: tuple[tuple[str, ...], ...] = (
    ("अ", "इ", "उ", "ण्"),
    ("ऋ", "ऌ", "क्"),
    ("ए", "ओ", "ङ्"),
    ("ऐ", "औ", "च्"),
    ("ह", "य", "व", "र", "ट्"),
    ("ल", "ण्"),
    ("ञ", "म", "ङ", "ण", "न", "म्"),
    ("झ", "भ", "ञ्"),
    ("घ", "ढ", "ध", "ष्"),
    ("ज", "ब", "ग", "ड", "द", "श्"),
    ("ख", "फ", "छ", "ठ", "थ", "च", "ट", "त", "व्"),
    ("क", "प", "य्"),
    ("श", "ष", "स", "र्"),
    ("ह", "ल्"),
)

_FLAT: list[str] = [ch for s in SHIVA_SUTRAS for ch in s]


def pratyahara(start: str, it_marker: str) -> tuple[str, ...]:
    """Expand 1.1.71 over a fixed small table without retaining user parameters."""
    if len(start) != 1 or len(it_marker) != 2 or not it_marker.endswith("्"):
        return ()
    out = []
    for ch in _FLAT:
        if out and ch == it_marker:
            return tuple(out)
        if (out or ch == start) and not ch.endswith("्"):
            out.append(ch)
    return ()


# --- Phase 1: Sapādasaptādhyāyī Svara Sandhi ---

SAVARNA_DIRGHA: dict[tuple[str, str], str] = {
    ("अ", "अ"): "आ", ("अ", "आ"): "आ", ("आ", "अ"): "आ", ("आ", "आ"): "आ",
    ("इ", "इ"): "ई", ("इ", "ई"): "ई", ("ई", "इ"): "ई", ("ई", "ई"): "ई",
    ("उ", "उ"): "ऊ", ("उ", "ऊ"): "ऊ", ("ऊ", "उ"): "ऊ", ("ऊ", "ऊ"): "ऊ",
    ("ऋ", "ऋ"): "ॠ",
}

GUNA: dict[tuple[str, str], str] = {
    ("अ", "इ"): "ए", ("आ", "इ"): "ए", ("अ", "ई"): "ए", ("आ", "ई"): "ए",
    ("अ", "उ"): "ओ", ("आ", "उ"): "ओ", ("अ", "ऊ"): "ओ", ("आ", "ऊ"): "ओ",
    ("अ", "ऋ"): "अर्", ("आ", "ऋ"): "अर्",
    ("अ", "ऌ"): "अल्", ("आ", "ऌ"): "अल्",
}

VRDDHI: dict[tuple[str, str], str] = {
    ("अ", "ए"): "ऐ", ("आ", "ए"): "ऐ", ("अ", "ऐ"): "ऐ", ("आ", "ऐ"): "ऐ",
    ("अ", "ओ"): "औ", ("आ", "ओ"): "औ", ("अ", "औ"): "औ", ("आ", "औ"): "औ",
}

YAN_MAP: dict[str, str] = {
    "इ": "य्", "ई": "य्",
    "उ": "व्", "ऊ": "व्",
    "ऋ": "र्", "ॠ": "र्",
    "ऌ": "ल्",
}

AYADI_MAP: dict[str, str] = {
    "ए": "अय्", "ओ": "अव्",
    "ऐ": "आय्", "औ": "आव्",
}

VOWELS = set(pratyahara("अ", "च्")) | {"आ", "ई", "ऊ", "ॠ"}


def apply_svara_sandhi(left_vowel: str, right_vowel: str) -> tuple[str, str]:
    """Apply ordered Pāṇinian vowel sandhi; returns (result, sutra_id)."""
    pair = (left_vowel, right_vowel)
    if pair in SAVARNA_DIRGHA:
        return SAVARNA_DIRGHA[pair], "6.1.101 (akaḥ savarṇe dīrghaḥ)"
    if pair in GUNA:
        return GUNA[pair], "6.1.87 (ād guṇaḥ)"
    if pair in VRDDHI:
        return VRDDHI[pair], "6.1.88 (vṛddhir eci)"
    if left_vowel in ("ए", "ओ") and right_vowel == "अ":
        return f"{left_vowel}ऽ", "6.1.109 (eṅaḥ padāntād ati)"
    if left_vowel in YAN_MAP and right_vowel in VOWELS:
        return YAN_MAP[left_vowel] + right_vowel, "6.1.77 (iko yaṇ aci)"
    if left_vowel in AYADI_MAP and right_vowel in VOWELS:
        return AYADI_MAP[left_vowel] + right_vowel, "6.1.78 (eco 'yavāyāvaḥ)"
    return left_vowel + right_vowel, "no_rule"


# --- Phase 2: Tripādī Vyañjana Sandhi (8.2.1 ordered) ---

JASH_MAP: dict[str, str] = {
    "क": "ग", "ख": "ग", "ग": "ग", "घ": "ग",
    "च": "ज", "छ": "ज", "ज": "ज", "झ": "ज",
    "ट": "ड", "ठ": "ड", "ड": "ड", "ढ": "ड",
    "त": "द", "थ": "द", "द": "द", "ध": "द",
    "प": "ब", "फ": "ब", "ब": "ब", "भ": "ब",
}

SHCUTVA_MAP: dict[str, str] = {
    "स": "श",
    "त": "च", "थ": "छ", "द": "ज", "ध": "झ", "न": "ञ",
}

PALATALS = {"श", "च", "छ", "ज", "झ", "ञ"}

# 8.4.55 khari ca: stop before a voiceless consonant -> voiceless unaspirated
CAR_MAP: dict[str, str] = {
    "क": "क", "ख": "क", "ग": "क", "घ": "क",
    "च": "च", "छ": "च", "ज": "च", "झ": "च",
    "ट": "ट", "ठ": "ट", "ड": "ट", "ढ": "ट",
    "त": "त", "थ": "त", "द": "त", "ध": "त",
    "प": "प", "फ": "प", "ब": "प", "भ": "प",
}
KHAR = set("खफछठथचटतकपशषस")

SHTUTVA_MAP = {"स": "ष", "त": "ट", "थ": "ठ", "द": "ड", "ध": "ढ", "न": "ण"}
ANUNASIKA_MAP = {"क": "ङ", "ग": "ङ", "ट": "ण", "ड": "ण",
                 "त": "न", "द": "न", "प": "म", "ब": "म"}
FOURTH_MAP = {"ग": "घ", "ज": "झ", "ड": "ढ", "द": "ध", "ब": "भ"}
CONSONANTS = set(pratyahara("ह", "ल्"))


def apply_tripadi_sandhi(left_word: str, right_word: str) -> tuple[str, list[str]]:
    """
    Apply Tripādī consonant sandhi in strict Pāṇinian order (8.2.1 pūrvatrāsiddham).
    Returns (combined_string, list_of_applied_sutras).
    """
    applied: list[str] = []
    if not left_word or not right_word:
        return left_word + right_word, applied

    l_last = left_word[-1]
    l_prev = left_word[-2] if len(left_word) >= 2 else ""
    r_first = right_word[0]

    # 8.2.39 jhalāṁ jaśo 'nte (word-final stop -> voiced unaspirated)
    if l_last == "्" and l_prev in JASH_MAP:
        voiced = JASH_MAP[l_prev]
        if voiced != l_prev:
            left_word = left_word[:-2] + voiced + "्"
            l_prev = voiced
            applied.append("8.2.39 (jhalāṁ jaśo'nte)")

    # 8.3.23 mo'nusvāraḥ (word-final म् before consonant -> अनुस्वार ं)
    if l_last == "्" and l_prev == "म" and r_first in CONSONANTS:
        left_word = left_word[:-2] + "ं"
        applied.append("8.3.23 (mo'nusvāraḥ)")

    # 8.4.40 stoḥ ścunā ścuḥ (dental/स before palatal -> palatal)
    if l_last == "्" and l_prev in SHCUTVA_MAP and r_first in PALATALS:
        left_word = left_word[:-2] + SHCUTVA_MAP[l_prev] + "्"
        applied.append("8.4.40 (stoḥ ścunā ścuḥ)")

    ends_halant = len(left_word) >= 2 and left_word[-1] == "्"
    stop = left_word[-2] if ends_halant else ""

    # 8.4.41 ṣṭunā ṣṭuḥ; 8.4.43 toḥ ṣi blocks t-varga before ष
    if stop in SHTUTVA_MAP and r_first in "षटठडढण" and (r_first != "ष" or stop == "स"):
        left_word = left_word[:-2] + SHTUTVA_MAP[stop] + "्"
        applied.append("8.4.41 (ṣṭunā ṣṭuḥ)")
    # 8.4.45 yaro 'nunāsike (optional between words; nasal form chosen)
    elif stop in ANUNASIKA_MAP and r_first in "ङञणनम":
        left_word = left_word[:-2] + ANUNASIKA_MAP[stop] + "्"
        applied.append("8.4.45 (yaro'nunāsike'nunāsiko vā)")
    # 8.4.60 torli
    elif stop in ("त", "द") and r_first == "ल":
        left_word = left_word[:-2] + "ल्"
        applied.append("8.4.60 (torli)")
    # 8.4.62 jhayo ho 'nyatarasyām (optional; assimilated form chosen)
    elif stop in FOURTH_MAP and r_first == "ह":
        right_word = FOURTH_MAP[stop] + right_word[1:]
        r_first = right_word[0]
        applied.append("8.4.62 (jhayo ho'nyatarasyām)")

    # 8.4.55 khari ca (runs last)
    if len(left_word) >= 2 and left_word[-1] == "्" and r_first in KHAR:
        stop = left_word[-2]
        if stop in CAR_MAP and CAR_MAP[stop] != stop:
            left_word = left_word[:-2] + CAR_MAP[stop] + "्"
            applied.append("8.4.55 (khari ca)")

    return left_word + right_word, applied


# --- Word-level joining ---

_MATRA_OF = {"आ": "ा", "इ": "ि", "ई": "ी", "उ": "ु", "ऊ": "ू", "ऋ": "ृ", "ॠ": "ॄ",
             "ऌ": "ॢ", "ए": "े", "ऐ": "ै", "ओ": "ो", "औ": "ौ"}
_VOWEL_OF = {m: v for v, m in _MATRA_OF.items()}
_INDEPENDENT = set(_MATRA_OF) | {"अ"}


def _is_consonant(ch: str) -> bool:
    return "\u0915" <= ch <= "\u0939"


def _compose(stem: str, sounds: str) -> str:
    """Write a phoneme result (e.g. 'अर्', 'य्अ') onto a stem as orthography."""
    out = stem
    if sounds and _is_consonant(sounds[0]) and out and _is_consonant(out[-1]):
        out += "्"
    for ch in sounds:
        if ch in _INDEPENDENT and out.endswith("्"):
            out = out[:-1] + _MATRA_OF.get(ch, "")
        elif ch in _INDEPENDENT and out and _is_consonant(out[-1]):
            out += _MATRA_OF.get(ch, "")
        else:
            out += ch
    return out


# Lexical exceptions (vārttikas on 6.1.89)
APAVADA_PAIRS = {
    ("अक्ष", "ऊहिनी"): "अक्षौहिणी",
    ("स्व", "ईर"): "स्वैर",
    ("प्र", "ऊह"): "प्रौह",
    ("प्र", "ऊढ"): "प्रौढ",
    ("प्र", "एष"): "प्रैष",
    ("दश", "ऋण"): "दशार्ण",
    ("ऋण", "ऋण"): "ऋणार्ण",
}
A_UPASARGAS = {"प्र", "परा", "अप", "अव", "उप"}


# Selected verbal forms only. The initial ऋ of a noun (e.g. ऋषि)
# does not establish the dhātu condition of 6.1.91.
PREFIX_VRDDHI = {
    verb: ("ार्" + verb[1:], "6.1.91 (upasargād ṛti dhātau)")
    for verb in ("ऋच्छति", "ऋच्छन्ति")
}
PREFIX_VRDDHI.update({
    verb: ("ै" + verb[1:], "6.1.89 (etyedhatyūṭhsu)")
    for verb in ("एति", "एधते")
})


def prefix_stem(prefix: str) -> str:
    return prefix.removesuffix("ा")


def apply_word_sandhi(left: str, right: str, dvivacana: bool = False) -> tuple[str, list[str]]:
    """Join two whole words; returns (result, applied_sutras).

    Set dvivacana=True when `left` is a dual form: that cannot be told from spelling.
    """
    left = unicodedata.normalize("NFC", left)
    right = unicodedata.normalize("NFC", right)
    if not left or not right:
        return left + right, []
    first, rest, last = right[0], right[1:], left[-1]

    if dvivacana and last in "ीूे" and first in _INDEPENDENT:
        return f"{left} {right}", ["1.1.11 (pragṛhya)"]
    if (left, right) in APAVADA_PAIRS:
        return APAVADA_PAIRS[(left, right)], ["6.1.89 (vārttika)"]
    if left in A_UPASARGAS and right in PREFIX_VRDDHI:
        ending, rule = PREFIX_VRDDHI[right]
        return prefix_stem(left) + ending, [rule]
    # 6.1.94 eṅi pararūpam; एति / एधति keep vṛddhi (6.1.89)
    if left in A_UPASARGAS and first in "एओ" and not right.startswith(("एति", "एध")):
        stem = prefix_stem(left)
        return stem + _MATRA_OF[first] + rest, ["6.1.94 (eṅi pararūpam)"]

    if last == "ः":
        from devanagari_lipi.visarga_sandhi import apply_visarga_sandhi
        joined, sutra = apply_visarga_sandhi(left, right)
        return joined, [sutra]

    if first in _INDEPENDENT:
        stem = vowel = None
        if last in _VOWEL_OF:
            stem, vowel = left[:-1], _VOWEL_OF[last]
        elif last in _INDEPENDENT:
            stem, vowel = left[:-1], last
        elif _is_consonant(last):
            stem, vowel = left, "अ"
        if vowel is not None:
            sounds, sutra = apply_svara_sandhi(vowel, first)
            if sutra != "no_rule":
                return _compose(stem, sounds) + rest, [sutra]

    joined, applied = apply_tripadi_sandhi(left, right)
    # a final halant consonant takes a following vowel as its matra
    cut = len(joined) - len(right)
    if first in _INDEPENDENT and joined[:cut].endswith("्"):
        joined = _compose(joined[:cut], first) + rest
    return joined, applied
