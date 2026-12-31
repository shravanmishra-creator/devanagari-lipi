"""Devanagari processing and selected Sanskrit Sandhi rules."""
from .inspector import inspect_text
from .panini_engine import pratyahara
from .sandhi import join_sandhi, split_sandhi
from .terminology import terminology
from .tokenizer import tokenize_aksharas
from .universal_adapter import normalize_and_gate, pack_akshara16
from .unicode_contract import unicode_runtime_status, require_target_unicode_version

__all__ = ["inspect_text", "pratyahara", "join_sandhi", "split_sandhi",
           "terminology", "tokenize_aksharas", "normalize_and_gate", "pack_akshara16",
           "unicode_runtime_status", "require_target_unicode_version"]
