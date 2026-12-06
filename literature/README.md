# Public Literature Evidence (`literature/`)

This directory contains disclosure-reviewed literature packages and their bibliographies, verification records, and reproducibility material.

## Governance & Disclosure Rules

1. **Historical Originals & Separate Corrections:** Approved historical reports are preserved byte-for-byte under `review-NNN/historical/` with an explicit `HISTORICAL_NOTICE.md`. When an original contains restricted information, keep it in the controlled archive and identify any approved redacted copy. Never silently overwrite historical reports; record all corrections in `bibliography.json` / `bibliography.csv`, `CITATION_VERIFICATION.md`, and `verification/`.
2. **Evidence Separation:** Every review must distinguish **primary original research**, **secondary review citations**, **agent interpretations**, **unverified/abstract-only claims**, **mismatches**, and **negative findings**. Agent-run checks are **not** independent Researcher/ChatGPT acceptance.
3. **Copyright & Data Isolation:** Keep publisher full texts, restricted experimental material, internal identifiers and secrets out of this directory. The verifier scans for configured indicators. Disclosure and license review remain separate responsibilities.
4. **Non-Approval Boundary:** Literature artifacts support planning and manuscript traceability only; they do **not** authorize experimental access, Stage B execution, model fitting, or novelty claims.
5. **Single Public Documentation Owner:** The assigned public documentation owner appends to the canonical notebook and prepares the combined draft. Literature authors prepare packages in separate worktrees and hand them off for disclosure review.
