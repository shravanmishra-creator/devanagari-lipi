# DLE-I: Linguistic engine consolidation

Status: **development candidate; not a qualified release**.

The first consolidation milestone preserves the standalone public beta and
corrects an observed Akshara16 capacity violation. It establishes the boundary
for future version-pinned Unicode infrastructure, without importing code or
data from other projects.

## Baseline and ownership

Public reference: commit e058c7973f253564580ed0c99527db2c5f1b6308,
package version 0.1.0b1. Preserve this commit and its existing API and checksum
contracts. Do not tag or publish a new release until the gates below pass.

| Domain | Owner / interface boundary |
| --- | --- |
| Unicode properties, scalar validation, normalization, segmentation standards | Versioned Unicode provider; independently qualified before admission |
| Orthographic akshara, Sandhi, morphology, linguistic dictionaries | Devanagari Lipi; pure functions and explicit bounded/versioned data contracts |
| Programming syntax, compiler, execution, virtual storage | Separate programming-language runtime; consumes linguistic services explicitly |
| Typography and shaping | Font/shaping layer; not the source of linguistic truth |
| HTTP/MCP and application adapters | Translate requests to the public linguistic API; no duplicated linguistic rules |

No new runtime dependency, third-party corpus, cryptography, source language
syntax, external service, shared storage or license change is introduced here.

## Implemented compatibility contract

- Six existing Unicode-dependent modules route NFC, general category and
  character-name operations through the standard-library facade in
  unicode_contract.py.
- The present backend is Python unicodedata. The actual UCD version is
  explicitly reported; the prospective pinned target is 15.1.0.
- unicode_runtime_status() never claims pinned-provider qualification.
  require_target_unicode_version() is an opt-in admission check; version
  equality alone does not establish conformance. Existing public calls remain
  host-version compatible and deliberately do not require the target yet.
- Host casefold, strip, isspace and other character predicates still exist;
  their semantics must be included in the future provider contract or
  explicitly separated. Aksharas are orthographic tokens, not a general
  implementation of Unicode grapheme-boundary rules or programming identifiers.
- pack_akshara16 rejects the 65,537th distinct NFC token with ValueError,
  while allowing 65,536 unique tokens and repeats at capacity. It preserves
  the original dictionary order, response keys and checksum domain for valid
  inputs. The gate remains advisory, not an identifier/security policy.
- packed_bytes estimates only uint16 ID storage. The dictionary, framing and
  transport are excluded; no versioned binary encoding or compression
  guarantee is introduced. The checksum is not authentication.

## Local evidence

The exact baseline was reconstructed from 42 tracked blobs, each verified
against its Git blob SHA. No original remote branch was modified.

| Gate | Result |
| --- | --- |
| Baseline regression | 18/18 tests passed |
| Candidate source regression | 28/28 tests passed (10 additional methods) |
| Candidate installed-wheel regression | 28/28 tests passed |
| Installed-wheel HTTP/MCP integration | 2/2 passed |
| uint16 boundary | Capacity accepted, repeated IDs accepted, one additional distinct token rejected |
| Seeded normalized packing | 512 deterministic subcases passed |
| Legacy differential | 537 cases, identical canonical result SHA-256 |
| Python / Unicode | 3.12.16 / 15.0.0, Linux x86-64 |
| Target version admission | Mismatch correctly reported; pinned provider not qualified |

Differential digest (same runtime, both trees):

    a2d32e27b5263662f553e6ee7afad69143407a378f53b0aa7064dbfbe5d58974

This is a curated/synthetic compatibility corpus, not independently annotated
linguistic ground truth. The overflow input is excluded from the differential
because it is an intentional behavior correction. The source-only MCP child
could not import the uninstalled package; rerunning against an installed wheel
resolved that setup error. Existing dependency deprecation/annotation warnings
were observed; no integration test failed on installation.

## Reproduce

Use an isolated Python environment with the declared package and optional
integration dependencies installed:

    python -m unittest discover -s tests -v
    python -m unittest tests.optional_integrations -v
    python examples/basic.py

For the differential, use the same interpreter and identical script in
both invocations, with BASE and CANDIDATE set to the two checkout directories.
Run from a directory outside both source trees; confirm PYTHONPATH points at
the intended checkout:

    PYTHONPATH="$BASE/src" python "$CANDIDATE/tests/dle_i_differential.py" > base.json
    PYTHONPATH="$CANDIDATE/src" python "$CANDIDATE/tests/dle_i_differential.py" > candidate.json
    cmp base.json candidate.json

The digest is comparable only for the same interpreter/UCD version. An
independently version-pinned backend requires new reference fixtures.

## Remaining qualification gates

1. Hosted Python matrix and Kotlin compile gate for this exact candidate.
2. Physical Android/Termux and Apple client qualification; independent Linux,
   Windows and macOS evaluation as relevant to supported platforms.
3. Approved Unicode provider: pinned data provenance, normalization reference
   fixtures, grapheme/orthographic segmentation distinction, identifier and
   confusable policy, parity, resource bounds and fail-closed version admission.
4. Independently reviewed linguistic corpus: documented rule coverage,
   forward exactness, reverse top-k accuracy, ambiguity and unsupported cases.
5. Versioned binary framing specification and independently validated decoder,
   bounds, dictionary cost, malformed-input handling and round-trip.
6. Data provenance/rights review before integrating vocabulary or code from
   any separate project; no release or deployment without owner approval.
7. Repeat benchmark and audit with exact candidate commit, platform metadata
   and no unexplained regressions.

A green existing suite is not a substitute for any of these gates.
