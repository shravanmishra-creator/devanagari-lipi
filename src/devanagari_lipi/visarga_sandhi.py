"""
visarga_sandhi.py — Pāṇinian Visarga Sandhi & Reversible Viccheda (Phase 5)

Implements core Aṣṭādhyāyī Visarga sūtras:
- 8.3.34 visarjanīyasya saḥ:   ः + च/छ -> श्च/श्छ; ः + ट/ठ -> ष्ट/ष्ठ; ः + त/थ -> स्त/स्थ
- 6.1.113 ato ror aplutād aplute: अः + अ -> ओऽ (avagraha)
- 6.1.114 haśi ca:              अः + voiced consonant -> ओ + consonant
- 8.2.66 sasajuṣo ruḥ (r-utva): इः/उः/आः etc. + vowel/voiced -> र् (repha)
"""

from __future__ import annotations

HARD_PALATAL = {"च", "छ"}
HARD_RETROFLEX = {"ट", "ठ"}
HARD_DENTAL = {"त", "थ"}
VOICED_CONS = {
    "ग", "घ", "ङ", "ज", "झ", "ञ", "ड", "ढ", "ण",
    "द", "ध", "न", "ब", "भ", "म", "य", "र", "ल", "व", "ह",
}
INDEP_VOWELS = {"अ", "आ", "इ", "ई", "उ", "ऊ", "ऋ", "ए", "ऐ", "ओ", "औ"}


REPHA_WORDS = ("पुनः", "प्रातः", "अन्तः")
VOWEL_MATRA = {"अ": "", "आ": "ा", "इ": "ि", "ई": "ी", "उ": "ु", "ऊ": "ू",
               "ऋ": "ृ", "ए": "े", "ऐ": "ै", "ओ": "ो", "औ": "ौ"}
MATRA_VOWEL = {m: v for v, m in VOWEL_MATRA.items() if m}
LENGTHEN = {"ि": "ी", "ु": "ू"}


def apply_visarga_sandhi(left: str, right: str) -> tuple[str, str]:
    """Apply forward Pāṇinian Visarga Sandhi between two padas."""
    if not left.endswith("ः") or not right:
        return left + right, "none"

    stem = left[:-1]
    r0 = right[0]

    # 6.1.132 etattadoḥ sulopaḥ: सः / एषः drop the visarga before a consonant
    if left in ("सः", "एषः") and "\u0915" <= r0 <= "\u0939":
        return f"{stem} {right}", "6.1.132 (etattadoḥ sulopo 'koranañsamāse hali)"

    # 8.3.34 visarjanīyasya saḥ (sibilant assimilation before voiceless stops)
    if r0 in HARD_PALATAL:
        return stem + "श्" + right, "8.3.34 (visarjanīyasya saḥ -> ś)"
    if r0 in HARD_RETROFLEX:
        return stem + "ष्" + right, "8.3.34 (visarjanīyasya saḥ -> ṣ)"
    if r0 in HARD_DENTAL:
        return stem + "स्" + right, "8.3.34 (visarjanīyasya saḥ -> s)"

    voiced = r0 in VOICED_CONS
    vowel = r0 in INDEP_VOWELS
    if not (voiced or vowel):
        return left + right, "8.3.15 (kharavasānayor visarjanīyaḥ)"

    short_a = bool(stem) and ("\u0915" <= stem[-1] <= "\u0939" or stem[-1] == "अ")
    long_a = bool(stem) and stem[-1] in ("ा", "आ")

    if left not in REPHA_WORDS:
        if short_a:
            # 6.1.113 ato ror aplutād aplute: अः + अ -> ओऽ
            if r0 == "अ":
                return stem + "ोऽ" + right[1:], "6.1.113 (ato ror aplutād aplute)"
            # 6.1.114 haśi ca: अः + voiced consonant -> ओ
            if voiced:
                return stem + "ो" + right, "6.1.114 (haśi ca)"
            # 8.3.19 lopaḥ śākalyasya: अः + other vowel -> अ, hiatus kept
            return f"{stem} {right}", "8.3.19 (lopaḥ śākalyasya)"
        if long_a:
            return f"{stem} {right}", "8.3.22 (hali sarveṣām)" if voiced else "8.3.19 (lopaḥ śākalyasya)"

    # 8.3.14 ro ri + 6.3.111: drop र् before र and lengthen अ, इ, उ
    if r0 == "र":
        if short_a:
            return f"{stem}ा{right}", "8.3.14 (ro ri)"
        if stem[-1] in LENGTHEN:
            return f"{stem[:-1]}{LENGTHEN[stem[-1]]} {right}", "8.3.14 (ro ri)"
        return f"{stem} {right}", "8.3.14 (ro ri)"

    # 8.2.66 sasajuṣo ruḥ: र् before a voiced consonant, or र + mātrā before a vowel
    if vowel:
        return stem + "र" + VOWEL_MATRA[r0] + right[1:], "8.2.66 (sasajuṣo ruḥ)"
    return stem + "र्" + right, "8.2.66 (sasajuṣo ruḥ)"


def propose_repha_vowel_splits(word: str) -> list[tuple[str, str, str]]:
    """Reverse र + mātrā (ः + vowel) and the lengthened पुनार- forms."""
    found: list[tuple[str, str, str]] = []
    for i in range(2, len(word)):
        if word[i] != "र" or word[i + 1:i + 2] == "्":
            continue
        head, tail = word[:i], word[i + 1:]
        pairs = []
        if head + "ः" in REPHA_WORDS or head[-1] in MATRA_VOWEL and head[-1] != "ा":
            v = MATRA_VOWEL.get(tail[:1], "अ")
            pairs.append((head + "ः", v + (tail[1:] if tail[:1] in MATRA_VOWEL else tail)))
        if head[-1] == "ा" and head[:-1] + "ः" in REPHA_WORDS:
            pairs.append((head[:-1] + "ः", word[i:]))
        for left, right in pairs:
            rebuilt, sutra = apply_visarga_sandhi(left, right)
            if rebuilt == word:
                found.append((left, right, sutra))
    return found


def propose_visarga_splits(word: str) -> list[tuple[str, str, str]]:
    """Reversibly split a fused Devanagari string back into visarga-ended left + right padas."""
    candidates: list[tuple[str, str, str]] = propose_repha_vowel_splits(word)
    n = len(word)

    for i in range(1, n - 1):
        # 1. 8.3.34: श्/ष्/स् + voiceless stop -> ः + stop
        if word[i] in ("श", "ष", "स") and i + 2 < n and word[i + 1] == "्":
            r0 = word[i + 2]
            if (
                (word[i] == "श" and r0 in HARD_PALATAL)
                or (word[i] == "ष" and r0 in HARD_RETROFLEX)
                or (word[i] == "स" and r0 in HARD_DENTAL)
            ):
                left = word[:i] + "ः"
                right = word[i + 2:]
                rebuilt, sutra = apply_visarga_sandhi(left, right)
                if rebuilt == word:
                    candidates.append((left, right, sutra))

        # 2. 6.1.113: ओऽ (ो + ऽ) -> ः + अ
        if word[i] == "ो" and i + 1 < n and word[i + 1] == "ऽ":
            left = word[:i] + "ः"
            right = "अ" + word[i + 2:]
            rebuilt, sutra = apply_visarga_sandhi(left, right)
            if rebuilt == word:
                candidates.append((left, right, sutra))

        # 3. 6.1.114: ो + voiced consonant -> ः + voiced consonant
        if word[i] == "ो" and i + 1 < n and word[i + 1] in VOICED_CONS:
            left = word[:i] + "ः"
            right = word[i + 1:]
            rebuilt, sutra = apply_visarga_sandhi(left, right)
            if rebuilt == word:
                candidates.append((left, right, sutra))

        # 4. 8.2.66: र् (र + ्) + vowel/voiced -> ः + rest
        if word[i] == "र" and i + 2 < n and word[i + 1] == "्":
            left = word[:i] + "ः"
            right = word[i + 2:]
            rebuilt, sutra = apply_visarga_sandhi(left, right)
            if rebuilt == word:
                candidates.append((left, right, sutra))

    return candidates
