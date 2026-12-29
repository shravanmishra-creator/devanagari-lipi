"""
for Termux / Android / edge devices (no FastAPI, Pydantic, or Rust needed).
"""
from __future__ import annotations
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse


from devanagari_lipi.terminology import terminology
from devanagari_lipi.panini_engine import apply_svara_sandhi, apply_word_sandhi, pratyahara
from devanagari_lipi.universal_adapter import normalize_and_gate, pack_akshara16, analyze_sandhi
from devanagari_lipi.security import (
    MAX_BODY_BYTES, MAX_TEXT_CHARS, MAX_WORD_CHARS, MAX_TOP_K, authorized)


class BadRequest(Exception):
    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.code = code


def _text(data: dict, name: str, limit: int) -> str:
    value = data.get(name)
    if not isinstance(value, str):
        raise BadRequest(400, f"{name} must be a string")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise BadRequest(400, "invalid Unicode") from None
    if len(value) > limit:
        raise BadRequest(413, f"{name} is too long")
    return value


class LipiHandler(BaseHTTPRequestHandler):
    timeout = 10  # seconds; drops stalled clients

    def log_message(self, format, *args):
        # The default logger includes raw query strings and request lines.
        pass

    def _send_json(self, code: int, payload: object) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise BadRequest(400, "bad Content-Length") from None
        if length < 0:
            raise BadRequest(400, "bad Content-Length")
        if length > MAX_BODY_BYTES:
            raise BadRequest(413, "request body too large")
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        except (ValueError, RecursionError):
            raise BadRequest(400, "invalid JSON") from None
        if not isinstance(data, dict):
            raise BadRequest(400, "JSON body must be an object")
        return data

    def _allowed(self) -> bool:
        if authorized(self.headers.get("Authorization"), self.client_address[0]):
            return True
        self._send_json(401, {"error": "unauthorized"})
        return False

    def do_GET(self) -> None:
        if len(self.path.partition("?")[2]) > 2048:
            self._send_json(414, {"error": "query too long"})
            return
        parsed = urlparse(self.path)
        if parsed.path != "/health" and not self._allowed():
            return
        if parsed.path == "/health":
            self._send_json(200, {"status": "ok", "engine": "devanagari-lipi-engine", "mode": "stdlib"})
        elif parsed.path == "/v1/terms":
            qs = parse_qs(parsed.query)
            try:
                rows = terminology(qs.get("q", [""])[-1], qs.get("category", [""])[-1],
                                   int(qs.get("limit", ["0"])[-1]), int(qs.get("offset", ["0"])[-1]))
            except ValueError:
                self._send_json(400, {"error": "invalid term query"})
                return
            self._send_json(200, rows)
        elif parsed.path == "/v1/pratyahara":
            qs = parse_qs(parsed.query)
            start = qs.get("start", ["अ"])[0]
            it_marker = qs.get("it_marker", ["च्"])[0]
            if len(start) > 1 or len(it_marker) > 2:
                self._send_json(400, {"error": "invalid symbols"})
                return
            self._send_json(200, {"start": start, "it_marker": it_marker, "phonemes": list(pratyahara(start, it_marker))})
        else:
            self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        if not self._allowed():
            return
        try:
            self._post(self._read_json())
        except BadRequest as err:
            self._send_json(err.code, {"error": str(err)})

    def _post(self, data: dict) -> None:
        if self.path == "/v1/verify":
            self._send_json(200, normalize_and_gate(_text(data, "text", MAX_TEXT_CHARS)))
        elif self.path == "/v1/tokenize":
            self._send_json(200, pack_akshara16(_text(data, "text", MAX_TEXT_CHARS)))
        elif self.path == "/v1/sandhi/split":
            top_k = data.get("top_k", 5)
            if type(top_k) is not int or not 1 <= top_k <= MAX_TOP_K:
                raise BadRequest(400, f"top_k must be 1..{MAX_TOP_K}")
            self._send_json(200, analyze_sandhi(_text(data, "word", MAX_WORD_CHARS), top_k=top_k))
        elif self.path == "/v1/sandhi/apply":
            left = _text(data, "left", MAX_WORD_CHARS)
            right = _text(data, "right", MAX_WORD_CHARS)
            if data.get("mode", "word") not in ("word", "svara"):
                raise BadRequest(400, "mode must be word or svara")
            if not isinstance(data.get("dvivacana", False), bool):
                raise BadRequest(400, "dvivacana must be boolean")
            if data.get("mode", "word") == "svara":
                res, sutra = apply_svara_sandhi(left, right)
                self._send_json(200, {"result": res, "sutras": [sutra]})
            else:
                res, sutras = apply_word_sandhi(left, right, dvivacana=data.get("dvivacana") is True)
                self._send_json(200, {"result": res, "sutras": sutras})
        else:
            self._send_json(404, {"error": "Not found"})


if __name__ == "__main__":
    host, port = "127.0.0.1", 8765
    print(f"Devanagari Lipi Engine (stdlib) listening on http://{host}:{port}")
    HTTPServer((host, port), LipiHandler).serve_forever()
