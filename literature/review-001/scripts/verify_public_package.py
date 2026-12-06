#!/usr/bin/env python3
"""Verify Literature Review 001 integrity and run a limited disclosure scan."""

import csv
import hashlib
import json
import re
import sys
from pathlib import Path, PurePosixPath

EXPECTED_HIST_SHA256 = "28cf7fbf92f2a7c3ee8e71e4d06e6a2de4f7596c642f7299401eff05f8a32f40"
MANIFEST_NAME = "SHA256SUMS"
MANIFEST_LINE = re.compile(r"([0-9a-f]{64})  (.+)")
DISCLOSURE_PATTERNS = {
    "local host path": re.compile(r"(?:^|[\s'\"`(])/(?:home|Users)/[A-Za-z0-9_.-]+"),
    "agent configuration path": re.compile(r"[.]gemini"),
    "session identifier": re.compile(r"\b[\da-f]{8}(?:-[\da-f]{4}){3}-[\da-f]{12}\b", re.IGNORECASE),
    "credential-like value": re.compile(
        r"\bgh[op]_[A-Za-z0-9_]+|\b(?:OPENALEX|NCBI)_API_KEY=['\"]?[A-Za-z0-9][A-Za-z0-9_-]+"
    ),
    "restricted experimental identifier": re.compile(r"\b(?:Exp[3-8]|[C]eARS)\b"),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def regular_files(root: Path):
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"symlink in package: {path.relative_to(root)}")
        if path.is_file():
            yield path


def verify_manifest(root: Path) -> int:
    files = {p.relative_to(root).as_posix(): p for p in regular_files(root)}
    manifest = files.pop(MANIFEST_NAME, None)
    if manifest is None:
        raise ValueError(f"{MANIFEST_NAME} missing")
    entries = {}
    for number, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
        match = MANIFEST_LINE.fullmatch(line)
        if not match:
            raise ValueError(f"malformed manifest line {number}")
        digest, name = match.groups()
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or path.as_posix() != name or "\\" in name:
            raise ValueError(f"unsafe manifest path on line {number}")
        if name in entries:
            raise ValueError(f"duplicate manifest entry: {name}")
        entries[name] = digest

    unlisted = sorted(files.keys() - entries.keys())
    missing = sorted(entries.keys() - files.keys())
    if unlisted or missing:
        raise ValueError(f"manifest coverage differs: unlisted={unlisted}; missing={missing}")
    for name, digest in entries.items():
        if sha256_file(files[name]) != digest:
            raise ValueError(f"checksum mismatch for {name}")
    return len(entries)


def scan_disclosure(root: Path) -> None:
    for path in regular_files(root):
        relative = path.relative_to(root)
        if path.suffix.lower() == ".pdf" or re.fullmatch(r"PMC\d+[.]txt", path.name, re.IGNORECASE):
            raise ValueError(f"full-text file indicator in {relative}")
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for category, pattern in DISCLOSURE_PATTERNS.items():
                if pattern.search(line):
                    raise ValueError(f"{category} flagged in {relative}:{number}")


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    try:
        # Scan first so a checksum failure cannot stand in for disclosure review.
        scan_disclosure(root.parent)
        entries = verify_manifest(root)
        if sha256_file(root / "historical/literature_review_001.md") != EXPECTED_HIST_SHA256:
            raise ValueError("historical report hash mismatch")

        bib = json.loads((root / "bibliography.json").read_text(encoding="utf-8"))
        reg = json.loads((root / "verification/REFERENCE_VERIFICATION_REGISTER.json").read_text(encoding="utf-8"))
        with (root / "verification/CLAIM_VERIFICATION_MATRIX.csv").open(encoding="utf-8") as f:
            claims = list(csv.DictReader(f))
        if (len(bib), len(reg), len(claims)) != (52, 52, 47):
            raise ValueError(f"unexpected counts bib={len(bib)} reg={len(reg)} claims={len(claims)}")
        if not all("evidence_origin" in record for record in (*reg, *claims)):
            raise ValueError("missing evidence_origin field")
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(
        f"PUBLIC PACKAGE VERIFIED: {entries} checksums with exact coverage, historical SHA-256 OK, "
        f"{len(bib)} refs, {len(claims)} claims. Limited disclosure scan found no configured indicators."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
