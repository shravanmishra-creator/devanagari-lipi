# Devanagari Lipi · देवनागरी लिपि

Public beta 0.1.0b1 · [हिन्दी](README.hi.md)

Segment Devanagari text, inspect Unicode characters, search technical vocabulary
and analyze selected Sanskrit Sandhi rules. Free for individual, noncommercial personal use under
the [Devanagari Lipi Personal Use License](LICENSE). Commercial or organizational
use, redistribution and shared hosting require separate permission from Shravan Mishra.

## Install from this directory

Use Python 3.11 or later in a virtual environment. The core uses only the
standard library at runtime.

```sh
python -m pip install .
python examples/basic.py
python -m unittest discover -s tests
```

```python
from devanagari_lipi import join_sandhi, split_sandhi, tokenize_aksharas

assert tokenize_aksharas("क्षत्रिय") == ["क्ष", "त्रि", "य"]
print(join_sandhi("च", "एव")["joined"])  # चैव
print(split_sandhi("चैव")[0]["sutra"])  # 6.1.88
```

## Optional services

```sh
python -m pip install ".[api,ai,test]"
python -m unittest tests.optional_integrations
python -m uvicorn devanagari_lipi.api_server:app --host 127.0.0.1 --port 8765 --no-access-log
```

For MCP stdio launch `python -m devanagari_lipi.mcp_server` using the installed
environment. For a basic local HTTP server without extras run
`python -m devanagari_lipi.stdlib_server` on the same port instead of Uvicorn.

See [HTTP and clients](api/README.md), [Unicode](unicode/README.md),
[limits](docs/architecture.md), [security](SECURITY.md) and [release gates](docs/release.md).

Development: [DLE-I qualification and remaining gates](docs/dle-i-qualification.md).
