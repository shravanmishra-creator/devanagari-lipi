"""Deterministic DLE-I regressions; not a full Unicode conformance corpus."""
from __future__ import annotations

import hashlib
import itertools
import random
import struct
import unicodedata
import unittest
from unittest.mock import patch

from devanagari_lipi import (
    inspect_text, normalize_and_gate, pack_akshara16,
    require_target_unicode_version, tokenize_aksharas, unicode_runtime_status,
)
from devanagari_lipi.unicode_contract import TARGET_UNICODE_VERSION
from devanagari_lipi.universal_adapter import AKSHARA16_CAPACITY


class Akshara16BoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Distinct NFC-stable letters with no combining marks, not synthetic mocks.
        chars = (chr(i) for i in range(0x110000)
                 if unicodedata.category(chr(i)) == "Lo"
                 and unicodedata.normalize("NFC", chr(i)) == chr(i))
        cls.real_letters = "".join(itertools.islice(chars, AKSHARA16_CAPACITY + 1))
        if len(cls.real_letters) != AKSHARA16_CAPACITY + 1:
            raise AssertionError("insufficient distinct assigned letters for boundary fixture")

    def test_exact_capacity_and_reuse(self):
        base = self.real_letters[:-1]
        text = base + base[0] + base[-1]
        result = pack_akshara16(text)
        self.assertEqual(result["unique_aksharas"], 65536)
        self.assertEqual(result["ids"][-3:], [65535, 0, 65535])
        self.assertEqual(max(result["ids"]), 65535)
        self.assertEqual("".join(result["vocab"][i] for i in result["ids"]), text)
        # Test actual representability, without defining a new wire format.
        self.assertEqual(len(struct.pack(f">{len(result['ids'])}H", *result["ids"])),
                         result["packed_bytes"])

    def test_capacity_plus_one_denied(self):
        with self.assertRaisesRegex(ValueError, r"capacity exceeded"):
            pack_akshara16(self.real_letters)

    def test_empty_and_repeated_tokens(self):
        empty = pack_akshara16("")
        self.assertEqual((empty["ids"], empty["vocab"], empty["packed_bytes"]), ([], [], 0))
        self.assertEqual(empty["compression_ratio"], 0.0)
        repeated = pack_akshara16("क" * 65537)
        self.assertEqual(repeated["unique_aksharas"], 1)
        self.assertEqual(repeated["token_count"], 65537)
        self.assertEqual(set(repeated["ids"]), {0})

    def test_legacy_shape_and_checksum(self):
        text = "क़ क्षत्रिय\n"
        normalized = unicodedata.normalize("NFC", text)
        result = pack_akshara16(text)
        self.assertEqual(set(result), {
            "ids", "vocab", "token_count", "unique_aksharas", "utf8_bytes",
            "packed_bytes", "compression_ratio", "sha3_512_seal", "gate_pass",
        })
        self.assertEqual(result["sha3_512_seal"], hashlib.sha3_512(
            b"devanagari-lipi/0.1/" + normalized.encode("utf-8")).hexdigest())
        self.assertEqual(result["utf8_bytes"], len(normalized.encode("utf-8")))
        self.assertEqual("".join(result["vocab"][i] for i in result["ids"]), normalized)
        self.assertEqual(result, pack_akshara16(normalized))


class UnicodeContractTests(unittest.TestCase):
    def test_actual_runtime_version_is_reported(self):
        result = unicode_runtime_status()
        self.assertEqual(result["backend"], "python-unicodedata")
        self.assertEqual(result["actual_version"], unicodedata.unidata_version)
        self.assertEqual(result["target_version"], TARGET_UNICODE_VERSION)
        self.assertEqual(result["version_matches_target"],
                         unicodedata.unidata_version == TARGET_UNICODE_VERSION)
        self.assertFalse(result["pinned_backend_qualified"])
        self.assertEqual(normalize_and_gate("क")["unicode_version"],
                         result["actual_version"])

    def test_opt_in_version_mismatch_denied(self):
        with patch("devanagari_lipi.unicode_contract.unicode_version", return_value="14.0.0"):
            with self.assertRaisesRegex(RuntimeError, "Unicode version mismatch"):
                require_target_unicode_version()
            self.assertFalse(unicode_runtime_status()["version_matches_target"])

    def test_version_match_does_not_claim_conformance(self):
        with patch("devanagari_lipi.unicode_contract.unicode_version", return_value=TARGET_UNICODE_VERSION):
            self.assertIsNone(require_target_unicode_version())
            self.assertTrue(unicode_runtime_status()["version_matches_target"])
            self.assertFalse(unicode_runtime_status()["pinned_backend_qualified"])

    def test_unicode_gate_remains_advisory(self):
        for text in ("क\u202e", "क\u0000"):
            with self.subTest(text=repr(text)):
                self.assertFalse(normalize_and_gate(text)["gate_pass"])
                self.assertFalse(pack_akshara16(text)["gate_pass"])
        for text in ("क्\u200dष", "क्\u200cष", "क ABC\n"):
            self.assertTrue(normalize_and_gate(text)["gate_pass"])
        with self.assertRaises(UnicodeEncodeError):
            normalize_and_gate("\ud800")

    def test_orthographic_fixtures(self):
        for text, expected in (
            ("क्षत्रिय", ["क्ष", "त्रि", "य"]),
            ("क्\u200dष", ["क्\u200dष"]),
            ("क्\u200cष", ["क्\u200c", "ष"]),
            ("क़्\u200dष", ["क़्\u200dष"]),
            ("क्ष्म्य", ["क्ष्म्य"]),
            ("मी\u0951ळे", ["मी\u0951", "ळे"]),
            ("क १।\n", ["क", " ", "१", "।", "\n"]),
        ):
            with self.subTest(text=text):
                self.assertEqual(tokenize_aksharas(text, keep_space=True), expected)
                self.assertEqual("".join(expected), text)
        self.assertEqual(inspect_text("\u200d")[0]["deva_type"], "JOIN_CONTROL")

    def test_seeded_lossless_normalized_packing(self):
        rng = random.Random(0xD1E1)
        alphabet = ("क", "ष", "्", "\u200c", "\u200d", "ा", "\u093c",
                    "ॐ", "़", "क़", "\u0951", " ", "\n", "A", "९", "।", "𐐀")
        for index in range(512):
            text = "".join(rng.choice(alphabet) for _ in range(rng.randrange(0, 96)))
            normalized = unicodedata.normalize("NFC", text)
            with self.subTest(case=index):
                self.assertEqual("".join(tokenize_aksharas(text, keep_space=True)), text)
                packed = pack_akshara16(text)
                self.assertEqual("".join(packed["vocab"][i] for i in packed["ids"]), normalized)
                self.assertEqual(packed, pack_akshara16(normalized))
                self.assertTrue(all(0 <= i <= 65535 for i in packed["ids"]))
                self.assertEqual(packed["packed_bytes"], 2 * len(packed["ids"]))
                self.assertEqual(packed["unique_aksharas"], len(set(packed["vocab"])))
