from devanagari_lipi import join_sandhi, split_sandhi, terminology, tokenize_aksharas

assert tokenize_aksharas("क्षत्रिय") == ["क्ष", "त्रि", "य"]
assert join_sandhi("च", "एव")["joined"] == "चैव"
assert split_sandhi("चैव")[0]["sutra"] == "6.1.88"
print(terminology("C++", limit=1))
