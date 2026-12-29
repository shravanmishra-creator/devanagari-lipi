# Design and limitations

The Python package contains Unicode inspection, akshara segmentation and a
word-level Sandhi engine. The API and MCP adapters call these same modules.
Forward rules include vowel combinations, selected prefix exceptions,
consonant assimilation and visarga changes. The splitter regenerates candidates
and checks them against forward rules. Lexical scores are heuristic. Confirm
grammatical context, especially candidates marked dvivacana. This covers only
a subset of Sanskrit grammar.

tokenize_aksharas(text, keep_space=True) preserves input. pack_akshara16
normalizes to NFC first. Its IDs are local to one vocabulary and packed_bytes
estimates two bytes per ID excluding dictionary and transport. The public beta
uses its own digest prefix. Digests are unkeyed checksums. They are incompatible
with earlier development builds and do not establish authenticity.
