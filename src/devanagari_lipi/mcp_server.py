"""
Install: pip install "mcp[cli]"
Run stdio server:    python -m devanagari_lipi.mcp_server
"""
from __future__ import annotations
from typing import Any, Literal, Annotated
from pydantic import Field



from mcp.server.fastmcp import FastMCP
from devanagari_lipi.security import MAX_TEXT_CHARS, MAX_WORD_CHARS, MAX_TOP_K
from devanagari_lipi.terminology import terminology
from devanagari_lipi.panini_engine import pratyahara, apply_svara_sandhi, apply_word_sandhi
from devanagari_lipi.universal_adapter import normalize_and_gate, pack_akshara16, analyze_sandhi

mcp = FastMCP("devanagari-lipi-engine")


Text = Annotated[str, Field(max_length=MAX_TEXT_CHARS)]
Word = Annotated[str, Field(max_length=MAX_WORD_CHARS)]


@mcp.tool()
def devanagari_verify(text: Text) -> dict[str, Any]:
    """Normalize Devanagari text to NFC and check for unassigned Vedic codepoints."""
    return normalize_and_gate(text)


@mcp.tool()
def akshara16_pack(text: Text) -> dict[str, Any]:
    """Segment Devanagari into Akshara-16 IDs with compression metrics and SHA3-512 seal."""
    return pack_akshara16(text)


@mcp.tool()
def panini_pratyahara(start: Annotated[str, Field(max_length=1)], it_marker: Annotated[str, Field(max_length=2)]) -> list[str]:
    """Expand a Pāṇinian Śivasūtra pratyāhāra (1.1.71), e.g., start='अ', it_marker='च्'."""
    return list(pratyahara(start, it_marker))


@mcp.tool()
def panini_sandhi_apply(left: Word, right: Word, mode: Literal["word", "svara"] = "word", dvivacana: bool = False) -> dict[str, Any]:
    """Join two words (mode="word") or two vowels (mode="svara")."""
    if mode == "svara":
        result, sutra = apply_svara_sandhi(left, right)
        return {"result": result, "sutras": [sutra]}
    result, sutras = apply_word_sandhi(left, right, dvivacana=dvivacana)
    return {"result": result, "sutras": sutras}


@mcp.tool()
def panini_sandhi_split(word: Word, top_k: Annotated[int, Field(ge=1, le=MAX_TOP_K)] = 5) -> dict[str, Any]:
    """Reversibly split a fused Sanskrit compound using Svara & Tripādī rules + lexicon ranking."""
    return analyze_sandhi(word, top_k=top_k)


@mcp.tool()
def devanagari_terms(q: Annotated[str, Field(max_length=128)] = "",
                     category: Annotated[str, Field(max_length=32)] = "",
                     limit: Annotated[int, Field(ge=0, le=100)] = 0,
                     offset: Annotated[int, Field(ge=0, le=1000000)] = 0) -> list[dict[str, Any]]:
    """Find technical identifiers, Devanagari labels and Unicode code points in either script."""
    return terminology(q, category, limit, offset)


if __name__ == "__main__":
    mcp.run()
