"""Offline display labels. Always preserve identifiers in executable text."""
import json
import unicodedata
from pathlib import Path
from typing import TypedDict


class Term(TypedDict):
    identifier: str
    category: str
    devanagari: str
    codepoints: list[str]


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate catalog key: {key}")
        result[key] = value
    return result


def _fold(text: str) -> str:
    return unicodedata.normalize("NFC", text.strip().casefold())


def _load():
    path = Path(__file__).parent / "technical_terms.json"
    groups = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    rows, index, identifiers = [], {}, set()
    for name, terms in groups.items():
        for key, label in terms.items():
            ident = _fold(key)
            if not ident or ident in identifiers or not _fold(label):
                raise ValueError(f"Invalid or duplicate identifier: {key}")
            identifiers.add(ident)
            forms = (ident, _fold(label))
            row = (name, key, unicodedata.normalize("NFC", label), forms)
            rows.append(row)
            for form in set(forms):
                index.setdefault(form, []).append(row)
    return rows, index


_ROWS, _INDEX = _load()


def terminology(q: str = "", category: str = "", limit: int = 0, offset: int = 0) -> list[Term]:
    """Exact hits precede substrings. Zero limit preserves full-catalog access."""
    if len(q) > 128 or len(category) > 32 or not 0 <= limit <= 100 or not 0 <= offset <= 1000000:
        raise ValueError("Invalid term query or page")
    query, group = _fold(q), _fold(category)

    def matches():
        yield from _INDEX.get(query, ())
        for row in _ROWS:
            forms = row[3]
            if query not in forms and (query in forms[0] or query in forms[1]):
                yield row

    results = []
    for name, key, label, _ in matches():
        if group and name != group:
            continue
        if offset:
            offset -= 1
            continue
        results.append(Term(identifier=key, category=name, devanagari=label,
                            codepoints=[f"U+{ord(ch):04X}" for ch in label]))
        if limit and len(results) == limit:
            break
    return results
