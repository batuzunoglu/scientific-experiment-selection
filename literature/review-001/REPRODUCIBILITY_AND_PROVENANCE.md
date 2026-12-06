# Reproducibility and AI-Assisted Research Provenance — Literature Review 001

## 1. Agent & Software Environment
- **Agent Harness:** Antigravity CLI `1.5.23`
- **Models & Reasoning Effort:** `Gemini 4 Neon (High)` (planning) and `Gemini 4 Hydrogen (Medium)` (execution)
- **Plugins:** `scientific-literature 1.1.0`, `chemistry 1.0.3`, `science-overview 1.0.0`
- **Runtime Tools:** Python `3.13.13`, `uv 0.13.4`, `jq 1.8.1`, `gh 2.46.0`, `git 2.53.0`
- **API Mode:** Keyless public queries (`OPENALEX_API_KEY`, `NCBI_API_KEY`, `USER_EMAIL` absent)

## 2. Dates & Archival Lineage
- **Literature Review 001 Execution (UTC):** `2026-12-04T03:13:27Z` – `2026-12-04T03:37:33Z`
- **Primary-Source Verification Audit (UTC):** `2026-12-06T03:09:14Z` – `2026-12-06T03:34:23Z`
- **Private Archive Provenance:** The original remains in the controlled archive. Verification snapshot `5cc04c0` and disclosure staging snapshot `b33c0d3` are identified in the [public integration record](https://github.com/batuzunoglu/scientific-experiment-selection/issues/56#issuecomment-7467077072).
- **Public-Safe Staging Base:** `batuzunoglu/scientific-experiment-selection` `main` at `86e922577d42314841d937effef46a77700d84a3`.

## 3. Runnable Verification & Reproducibility Scripts
- [`scripts/parse_lit.py`](scripts/parse_lit.py): Normalizes and deduplicates OpenAlex, PubMed, and Europe PMC JSON search outputs.
- [`scripts/verify_public_package.py`](scripts/verify_public_package.py): Verifies `SHA256SUMS`, byte-identity of historical `literature_review_001.md` (`28cf7fbf92f2a7c3ee8e71e4d06e6a2de4f7596c642f7299401eff05f8a32f40`), JSON/CSV record counts (`52` refs, `47` claims), and configured disclosure indicators. The scan is limited and does not determine copyright compliance.

Run from the repository root:
```bash
python3 literature/review-001/scripts/verify_public_package.py
```

## 4. Redactions & Unavailable Material (Explicitly Marked)
- **Redacted for Public Safety:** Internal conversation IDs, local host filesystem paths/usernames, private experimental identifiers, private-only repository URLs, and unnecessary per-step session token/UI quota telemetry.
- **Unavailable / Excluded:** Raw API JSON response snapshots, downloaded Europe PMC OA full-text `.txt` files (excluded for copyright hygiene), paywalled abstracts/full texts for `R22` and `R23`, and post-run CLI quota deltas (`Unavailable / not recorded`), and the original package builder (absent from the approved staging snapshot). The public parser and verifier are available.
