"""Devanagari processing and selected Sanskrit Sandhi rules."""
from .inspector import inspect_text
from .panini_engine import pratyahara
from .sandhi import join_sandhi, split_sandhi
from .terminology import terminology
from .tokenizer import tokenize_aksharas
from .universal_adapter import normalize_and_gate, pack_akshara16

__all__ = ["inspect_text", "pratyahara", "join_sandhi", "split_sandhi",
           "terminology", "tokenize_aksharas", "normalize_and_gate", "pack_akshara16"]
