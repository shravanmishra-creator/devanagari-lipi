"""Optional integration suite. Run with python -m unittest tests.optional_integrations."""
import os
import sys
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from devanagari_lipi.api_server import app


class IntegrationTests(unittest.IsolatedAsyncioTestCase):
    @patch.dict(os.environ, LIPI_API_KEY="test-only")
    def test_contract(self):
        with TestClient(app) as client:
            paths = client.get("/openapi.json").json()["paths"]
            self.assertEqual(client.post("/v1/verify", json={"text": "क"}).status_code, 401)
            client.headers["Authorization"] = "Bearer test-only"
            for path, data, field, expected in [
                ("verify", {"text": "क"}, "was_nfc", True),
                ("tokenize", {"text": "क्ष"}, "vocab", ["क्ष"]),
                ("sandhi/apply", {"left": "च", "right": "एव"}, "result", "चैव"),
                ("sandhi/split", {"word": "चैव", "top_k": 1}, "count", 1),
            ]:
                route = "/v1/" + path
                self.assertTrue(paths[route]["post"]["security"])
                self.assertEqual(client.post(route, json=data).json()[field], expected)
            page = client.get("/v1/terms?limit=2&offset=1")
            self.assertEqual(len(page.json()), 2)
            self.assertEqual(page.headers["cache-control"], "no-store")
            self.assertEqual(client.get("/v1/terms?limit=101").status_code, 422)
            terms = client.get("/v1/terms", params={"q": "C++"}).json()
            self.assertEqual(terms[0]["devanagari"], "सी प्लस प्लस")
            response = client.get("/v1/pratyahara", params={"start": "इ", "it_marker": "क्"})
            self.assertEqual(response.json()["phonemes"], list("इउऋऌ"))
            self.assertEqual(client.post("/v1/sandhi/split", json={"word": "चैव", "top_k": 0}).status_code, 422)

    async def test_mcp_stdio(self):
        server = StdioServerParameters(command=sys.executable, args=["-m", "devanagari_lipi.mcp_server"])
        async with stdio_client(server) as streams, ClientSession(*streams) as session:
            await session.initialize()
            self.assertIn("devanagari_terms", [tool.name for tool in (await session.list_tools()).tools])
            terms = await session.call_tool("devanagari_terms", {"q": "पाइथन"})
            self.assertFalse(terms.isError)
            self.assertIn("Python", terms.content[0].text)
            result = await session.call_tool("panini_sandhi_apply", {"left": "च", "right": "एव"})
            self.assertFalse(result.isError)
            self.assertEqual(result.structuredContent["result"], "चैव")
