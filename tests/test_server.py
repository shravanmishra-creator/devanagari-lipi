from __future__ import annotations

import http.client
import json
import os
import threading
import unittest
from http.server import HTTPServer
from unittest import mock

from devanagari_lipi.security import MAX_BODY_BYTES, MAX_TEXT_CHARS, authorized
from devanagari_lipi.stdlib_server import LipiHandler


class Quiet(LipiHandler):
    def log_message(self, *args) -> None:
        pass


class SecurityGuardTests(unittest.TestCase):
    def test_loopback_hosts_when_key_unset(self) -> None:
        with mock.patch.dict(os.environ, {"LIPI_API_KEY": ""}):
            for host in (
                "127.0.0.1",
                "::1",
                "[::1]",
                "::1%lo0",
                "::ffff:127.0.0.1",
                "localhost",
            ):
                with self.subTest(host=host):
                    self.assertTrue(authorized(None, host))

            for host in (
                "192.168.1.5",
                "10.0.0.2",
                "2001:db8::1",
                "::ffff:192.168.1.5",
                "",
            ):
                with self.subTest(host=host):
                    self.assertFalse(authorized(None, host))

    def test_bearer_token_validation_when_key_set(self) -> None:
        with mock.patch.dict(os.environ, {"LIPI_API_KEY": "test-only"}):
            self.assertTrue(authorized("Bearer test-only", "192.168.1.5"))
            self.assertTrue(authorized("bearer test-only", "127.0.0.1"))
            for header in (
                None,
                "",
                "Basic test-only",
                "Bearer wrong",
                "Bearer test-only extra",
                "Bearer",
            ):
                with self.subTest(header=header):
                    self.assertFalse(authorized(header, "127.0.0.1"))


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = HTTPServer(("127.0.0.1", 0), Quiet)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def post(self, body: bytes, headers: dict | None = None) -> int:
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        conn.request("POST", "/v1/tokenize", body, headers or {})
        status = conn.getresponse().status
        conn.close()
        return status

    def test_auth_and_bad_input(self) -> None:
        good = json.dumps({"text": "क"}).encode()
        with mock.patch.dict(os.environ, {"LIPI_API_KEY": ""}):
            self.assertEqual(self.post(good), 200)
            self.assertEqual(self.post(b"{bad"), 400)
            self.assertEqual(self.post(b"[1]"), 400)
            self.assertEqual(self.post(b'{"text": 5}'), 400)
            self.assertEqual(self.post(b"", {"Content-Length": str(MAX_BODY_BYTES + 1)}), 413)
            self.assertFalse(authorized(None, "192.168.1.5"))
        with mock.patch.dict(os.environ, {"LIPI_API_KEY": "test-only"}):
            self.assertEqual(self.post(good), 401)
            self.assertEqual(self.post(good, {"Authorization": "Bearer test-only"}), 200)
    def test_wrong_bearer_token_returns_401(self) -> None:
        body = json.dumps({"text": "क"}).encode("utf-8")
        with mock.patch.dict(os.environ, {"LIPI_API_KEY": "test-only"}):
            self.assertEqual(self.post(body, {"Authorization": "Bearer wrong"}), 401)

    def test_oversized_body_returns_413(self) -> None:
        oversized = b"a" * (MAX_BODY_BYTES + 1)
        with mock.patch.dict(os.environ, {"LIPI_API_KEY": ""}):
            self.assertEqual(
                self.post(oversized, {"Content-Length": str(len(oversized))}),
                413,
            )

    def test_text_length_limit_boundary(self) -> None:
        with mock.patch.dict(os.environ, {"LIPI_API_KEY": ""}):
            at_limit = json.dumps({"text": "क" * MAX_TEXT_CHARS}).encode("utf-8")
            over_limit = json.dumps({"text": "क" * (MAX_TEXT_CHARS + 1)}).encode("utf-8")
            self.assertEqual(self.post(at_limit), 200)
            self.assertEqual(self.post(over_limit), 413)



    @mock.patch.dict(os.environ, LIPI_API_KEY="test-only")
    def test_terms(self):
        from devanagari_lipi.terminology import terminology

        from contextlib import closing
        with closing(http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)) as conn:
            conn.request("GET", "/v1/terms")
            self.assertEqual(conn.getresponse().status, 401)
            conn.request("GET", "/v1/terms?q=C%2B%2B&category=language",
                         headers={"Authorization": "Bearer test-only"})
            self.assertEqual(json.load(conn.getresponse()), terminology("C++", "language"))
