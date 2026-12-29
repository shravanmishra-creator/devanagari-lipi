import unittest
import unicodedata

from devanagari_lipi.sandhi import join_sandhi, split_sandhi


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


class SandhiEngineTests(unittest.TestCase):
    def test_nfc_sandhi_table(self) -> None:
        cases = [
            ("जगत्", "ईश", "जगदीश"),
            ("सत्", "चित्", "सच्चित्"),
            ("तत्", "लीन", "तल्लीन"),
            ("सम्", "सार", "संसार"),
            ("नमः", "ते", "नमस्ते"),
            ("निः", "चल", "निश्चल"),
            ("धनुः", "टङ्कार", "धनुष्टङ्कार"),
            ("मनः", "रथ", "मनोरथ"),
            ("प्रथमः", "अध्याय", "प्रथमोऽध्याय"),
        ]
        for left, right, want_joined in cases:
            with self.subTest(pair=f"{left}+{right}"):
                got = join_sandhi(left, right)
                self.assertEqual(got["joined"], nfc(want_joined))


def run_tests() -> int:
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(SandhiEngineTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run_tests())

class TripadiChartvaTests(unittest.TestCase):
    def test_khari_ca(self) -> None:
        from devanagari_lipi.panini_engine import apply_tripadi_sandhi

        for left, right, want in [
            ("सत्", "चित्", "सच्चित्"),
            ("तत्", "च", "तच्च"),
            ("वाक्", "पति", "वाक्पति"),
        ]:
            with self.subTest(pair=f"{left}+{right}"):
                self.assertEqual(apply_tripadi_sandhi(left, right)[0], want)

class WordSandhiTests(unittest.TestCase):
    def test_word_level_joining(self) -> None:
        from devanagari_lipi.panini_engine import apply_word_sandhi

        for left, right, want in [
            ("जगत्", "ईश", "जगदीश"),
            ("वाक्", "ईश", "वागीश"),
            ("अहम्", "अपि", "अहमपि"),
            ("देव", "इन्द्र", "देवेन्द्र"),
            ("महा", "ईश", "महेश"),
            ("महा", "ऋषि", "महर्षि"),
            ("हिम", "आलय", "हिमालय"),
            ("इति", "अपि", "इत्यपि"),
            ("नदी", "अत्र", "नद्यत्र"),
            ("मधु", "अरि", "मध्वरि"),
            ("गै", "अक", "गायक"),
            ("हरे", "अव", "हरेऽव"),
            ("सदा", "एव", "सदैव"),
            ("सत्", "चित्", "सच्चित्"),
        ]:
            with self.subTest(pair=f"{left}+{right}"):
                self.assertEqual(apply_word_sandhi(left, right)[0], want)

class VyanjanaSandhiTests(unittest.TestCase):
    def test_tripadi_consonant_rules(self) -> None:
        from devanagari_lipi.panini_engine import apply_word_sandhi

        for left, right, want in [
            ("तत्", "टीका", "तट्टीका"),
            ("रामस्", "षष्ठः", "रामष्षष्ठः"),
            ("सत्", "षट्", "सत्षट्"),
            ("तत्", "लीन", "तल्लीन"),
            ("तत्", "मय", "तन्मय"),
            ("वाक्", "मय", "वाङ्मय"),
            ("तत्", "हित", "तद्धित"),
            ("वाक्", "हरि", "वाग्घरि"),
            ("सत्", "चित्", "सच्चित्"),
        ]:
            with self.subTest(pair=f"{left}+{right}"):
                self.assertEqual(apply_word_sandhi(left, right)[0], want)

class VisargaSandhiTests(unittest.TestCase):
    def test_visarga_forward_and_reverse(self) -> None:
        from devanagari_lipi.visarga_sandhi import apply_visarga_sandhi, propose_visarga_splits

        for left, right, want in [
            ("रामः", "आगतः", "राम आगतः"),
            ("देवाः", "इह", "देवा इह"),
            ("देवाः", "गच्छन्ति", "देवा गच्छन्ति"),
            ("सः", "गच्छति", "स गच्छति"),
            ("एषः", "कविः", "एष कविः"),
            ("सः", "अपि", "सोऽपि"),
            ("हरिः", "रम्यः", "हरी रम्यः"),
            ("हरिः", "अत्र", "हरिरत्र"),
            ("पुनः", "अपि", "पुनरपि"),
            ("पुनः", "रमते", "पुनारमते"),
            ("पुनः", "जन्म", "पुनर्जन्म"),
        ]:
            with self.subTest(pair=f"{left}+{right}"):
                self.assertEqual(apply_visarga_sandhi(left, right)[0], want)

        for word, pair in [("पुनरपि", ("पुनः", "अपि")), ("पुनारमते", ("पुनः", "रमते")),
                           ("हरिरत्र", ("हरिः", "अत्र"))]:
            with self.subTest(word=word):
                self.assertIn(pair, [(l, r) for l, r, _ in propose_visarga_splits(word)])

class TokenizerTests(unittest.TestCase):
    def test_clusters(self) -> None:
        from devanagari_lipi.tokenizer import tokenize_aksharas

        for text, want in [
            ("क्षत्रिय", ["क्ष", "त्रि", "य"]),
            ("क्\u200dष", ["क्\u200dष"]),
            ("क्\u200cष", ["क्\u200c", "ष"]),
            ("मी\u0951ळे", ["मी\u0951", "ळे"]),
            ("तत्", ["त", "त्"]),
            ("क १।", ["क", "१", "।"]),
        ]:
            with self.subTest(text=text):
                self.assertEqual(tokenize_aksharas(text), want)

    def test_packing_is_lossless(self) -> None:
        from devanagari_lipi.universal_adapter import pack_akshara16

        text = nfc("धर्मक्षेत्रे कुरुक्षेत्रे ॥१॥ abc\n")
        packed = pack_akshara16(text)
        self.assertEqual("".join(packed["vocab"][i] for i in packed["ids"]), text)


class PaniniPrecisionTests(unittest.TestCase):
    def test_prefix_precedence(self):
        for left, right, word, rule in [
            ("प्र", "ऋच्छति", "प्रार्च्छति", "6.1.91"),
            ("उप", "ऋच्छन्ति", "उपार्च्छन्ति", "6.1.91"),
            ("प्र", "एति", "प्रैति", "6.1.89"),
            ("उप", "एधते", "उपैधते", "6.1.89"),
            ("सत्", "चित्", "सच्चित्", "8.4.40"),
        ]:
            with self.subTest(word=word):
                result = join_sandhi(left, right)
                self.assertEqual(result["joined"], word)
                self.assertIn(rule, result["rule"])
                best = split_sandhi(word)[0]
                self.assertEqual((best["left"], best["right"], best["sutra"]), (left, right, rule))
        self.assertEqual(join_sandhi("महा", "ऋषि")["joined"], "महर्षि")
        self.assertTrue(join_sandhi("उप", "ऋषि")["rule"].startswith("6.1.87"))

    def test_blocked_generic_splits(self):
        for word, pair in [("प्रैजते", ("प्र", "एजते")), ("प्रोह", ("प्र", "ऊह")),
                           ("हरि एतौ", ("हरि", "एतौ"))]:
            self.assertNotIn(pair, [(s["left"], s["right"]) for s in split_sandhi(word)])


class TerminologyTests(unittest.TestCase):
    def test_catalog(self):
        from devanagari_lipi.terminology import terminology

        terms = terminology()
        self.assertEqual({t["category"] for t in terms},
                         {"protocol", "language", "web", "unicode", "platform", "programming", "ai",
                          "vedic", "grammar", "math", "localization"})
        self.assertEqual(len(terms), len({t["identifier"].casefold() for t in terms}))
        for term in terms:
            label = term["devanagari"]
            self.assertEqual(label, nfc(label))
            self.assertRegex(label, "[ऀ-ॿ]")
            self.assertEqual(label, "".join(chr(int(cp[2:], 16)) for cp in term["codepoints"]))

    def test_lookup(self):
        from devanagari_lipi.terminology import terminology

        self.assertEqual(terminology("http")[0]["identifier"], "HTTP")
        self.assertEqual(terminology("C++")[0]["devanagari"], "सी प्लस प्लस")
        self.assertEqual(terminology("फ़ाइल")[0]["identifier"], "file")
        self.assertEqual(terminology("पाइथन", "protocol"), [])
        self.assertEqual(terminology("C#", "language")[0]["identifier"], "C#")
