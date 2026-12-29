"""
Install: pip install fastapi uvicorn pydantic
Run:     uvicorn devanagari_lipi.api_server:app --host 127.0.0.1 --port 8765
Docs:    http://localhost:8765/docs
"""
from __future__ import annotations
import os
from typing import Literal


from fastapi import Query, Depends, FastAPI, HTTPException, Request
from fastapi.security import HTTPBearer
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from devanagari_lipi.terminology import terminology
from devanagari_lipi.panini_engine import apply_svara_sandhi, apply_word_sandhi, pratyahara
from devanagari_lipi.universal_adapter import normalize_and_gate, pack_akshara16, analyze_sandhi
from devanagari_lipi.security import (
    MAX_BODY_BYTES, MAX_TEXT_CHARS, MAX_WORD_CHARS, MAX_TOP_K, authorized)

app = FastAPI(
    title="Devanagari Lipi Engine API",
    version="0.1.0b1",
    description="Pāṇinian Aṣṭādhyāyī Sandhi, Akshara-16 Tokenization & Unicode inspection API",
)


origins = [o.strip() for o in os.getenv("LIPI_WEB_ORIGINS", "").split(",") if o.strip()]
if "*" in origins:
    raise ValueError("Set explicit LIPI_WEB_ORIGINS")
if origins:
    app.add_middleware(CORSMiddleware, allow_origins=origins,
                       allow_methods=["GET", "POST"], allow_headers=["Authorization", "Content-Type"])


def require_key(request: Request, _bearer=Depends(HTTPBearer(auto_error=False))) -> None:
    authorization = request.headers.get("authorization")
    host = request.client.host if request.client else ""
    if not authorized(authorization, host):
        raise HTTPException(401, "unauthorized")


@app.middleware("http")
async def limit_body(request: Request, call_next):
    if request.method == "POST":
        length = request.headers.get("content-length", "")
        if not length.isdigit():
            return JSONResponse({"error": "Content-Length required"}, 411)
        if int(length) > MAX_BODY_BYTES:
            return JSONResponse({"error": "request body too large"}, 413)
    if len(request.scope.get("query_string", b"")) > 2048:
        return JSONResponse({"error": "query too long"}, 414)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


GUARD = [Depends(require_key)]


class TextRequest(BaseModel):
    text: str = Field(max_length=MAX_TEXT_CHARS)


class SandhiSplitRequest(BaseModel):
    word: str = Field(max_length=MAX_WORD_CHARS)
    top_k: int = Field(5, strict=True, ge=1, le=MAX_TOP_K)


class SandhiApplyRequest(BaseModel):
    left: str = Field(max_length=MAX_WORD_CHARS)
    right: str = Field(max_length=MAX_WORD_CHARS)
    mode: Literal["word", "svara"] = "word"
    dvivacana: bool = Field(False, strict=True)


class Verification(BaseModel):
    text: str
    was_nfc: bool
    unassigned_vedic: list[str]
    gate_pass: bool
    issues: list[str]
    unicode_version: str


class Tokens(BaseModel):
    ids: list[int]
    vocab: list[str]
    token_count: int
    unique_aksharas: int
    utf8_bytes: int
    packed_bytes: int
    compression_ratio: float
    sha3_512_seal: str
    gate_pass: bool


class Candidate(BaseModel):
    left: str
    right: str
    sutra: str
    score: float
    dvivacana: bool = False


class Analysis(BaseModel):
    word: str
    splits: list[Candidate]
    count: int


class Join(BaseModel):
    result: str
    sutras: list[str]


class Expansion(BaseModel):
    start: str
    it_marker: str
    phonemes: list[str]


@app.get("/health", operation_id="health")
def health() -> dict[str, str]:
    return {"status": "ok", "engine": "devanagari-lipi-engine", "spec": "v1"}


@app.post("/v1/verify", dependencies=GUARD, operation_id="verify",
          response_model=Verification)
def verify(req: TextRequest):
    return normalize_and_gate(req.text)


@app.post("/v1/tokenize", dependencies=GUARD, operation_id="tokenize",
          response_model=Tokens)
def tokenize(req: TextRequest):
    return pack_akshara16(req.text)


@app.post("/v1/sandhi/split", dependencies=GUARD, operation_id="sandhi_split",
          response_model=Analysis, response_model_exclude_unset=True)
def sandhi_split(req: SandhiSplitRequest):
    return analyze_sandhi(req.word, top_k=req.top_k)


@app.post("/v1/sandhi/apply", dependencies=GUARD, operation_id="sandhi_apply",
          response_model=Join)
def sandhi_apply(req: SandhiApplyRequest):
    if req.mode == "svara":
        res, sutra = apply_svara_sandhi(req.left, req.right)
        return {"result": res, "sutras": [sutra]}
    res, sutras = apply_word_sandhi(req.left, req.right, dvivacana=req.dvivacana)
    return {"result": res, "sutras": sutras}


@app.get("/v1/pratyahara", dependencies=GUARD, operation_id="get_pratyahara",
          response_model=Expansion)
def get_pratyahara(start: str = Query(max_length=1), it_marker: str = Query(max_length=2)):
    return {"start": start, "it_marker": it_marker, "phonemes": list(pratyahara(start, it_marker))}


class TechnicalTerm(BaseModel):
    identifier: str
    category: str
    devanagari: str
    codepoints: list[str]


@app.get("/v1/terms", dependencies=GUARD, operation_id="devanagari_terms",
         response_model=list[TechnicalTerm])
def get_terms(q: str = Query("", max_length=128), category: str = Query("", max_length=32),
              limit: int = Query(0, ge=0, le=100), offset: int = Query(0, ge=0, le=1000000)):
    """Search technical identifiers and Devanagari labels, exact matches first."""
    return terminology(q, category, limit, offset)
