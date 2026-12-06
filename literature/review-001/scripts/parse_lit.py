#!/usr/bin/env python3
"""Helper script to normalize, deduplicate, and summarize OpenAlex, PubMed, and Europe PMC JSON results."""

import json
import sys
from pathlib import Path
from typing import Any


def reconstruct_abstract(inv_idx: dict[str, list[int]] | None) -> str:
    if not inv_idx or not isinstance(inv_idx, dict):
        return ""
    words: list[tuple[int, str]] = []
    for word, positions in inv_idx.items():
        for pos in positions:
            words.append((pos, word))
    words.sort(key=lambda x: x[0])
    return " ".join(w for _, w in words)


def norm_doi(doi: str | None) -> str:
    if not doi:
        return ""
    d = doi.strip().lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if d.startswith(prefix):
            d = d[len(prefix):]
    return d.strip()


def parse_openalex(data: Any) -> list[dict[str, Any]]:
    items = data.get("results", [data] if isinstance(data, dict) and "id" in data else [])
    out = []
    for w in items:
        auths = [
            a.get("author", {}).get("display_name", "")
            for a in (w.get("authorships") or [])
            if a.get("author", {}).get("display_name")
        ]
        loc = w.get("primary_location") or {}
        src = (loc.get("source") or {}).get("display_name", "")
        oa = w.get("open_access") or {}
        ids = w.get("ids") or {}
        doi = norm_doi(w.get("doi") or ids.get("doi"))
        out.append({
            "source": "OpenAlex",
            "openalex_id": w.get("id", ""),
            "pmid": (ids.get("pmid") or "").replace("https://pubmed.ncbi.nlm.nih.gov/", "").strip("/"),
            "pmcid": (ids.get("pmcid") or "").replace("https://pmc.ncbi.nlm.nih.gov/articles/", "").strip("/"),
            "doi": doi,
            "title": w.get("display_name") or "",
            "authors": "; ".join(auths[:8]) + (" et al." if len(auths) > 8 else ""),
            "first_author": auths[0] if auths else "",
            "year": w.get("publication_year"),
            "venue": src,
            "type": w.get("type") or "",
            "cited_by_count": w.get("cited_by_count"),
            "is_oa": oa.get("is_oa"),
            "abstract": reconstruct_abstract(w.get("abstract_inverted_index")),
            "url": f"https://doi.org/{doi}" if doi else w.get("id", ""),
        })
    return out


def parse_pubmed(data: Any) -> list[dict[str, Any]]:
    if not isinstance(data, list):
        return []
    out = []
    for r in data:
        doi = norm_doi(r.get("doi"))
        auths = r.get("authors") or []
        if isinstance(auths, list):
            auth_str = "; ".join(auths[:8]) + (" et al." if len(auths) > 8 else "")
            first_a = auths[0] if auths else ""
        else:
            auth_str = str(auths)
            first_a = auth_str.split(",")[0]
        pubdate = str(r.get("pubdate") or "")
        year = pubdate[:4] if len(pubdate) >= 4 and pubdate[:4].isdigit() else None
        pmid = str(r.get("pmid") or "")
        out.append({
            "source": "PubMed",
            "openalex_id": "",
            "pmid": pmid,
            "pmcid": "",
            "doi": doi,
            "title": (r.get("title") or "").rstrip("."),
            "authors": auth_str,
            "first_author": first_a,
            "year": int(year) if year else None,
            "venue": r.get("journal") or "",
            "type": "article",
            "cited_by_count": None,
            "is_oa": None,
            "abstract": r.get("abstract") or "",
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
        })
    return out


def parse_europepmc(data: Any) -> list[dict[str, Any]]:
    items = data.get("results", []) if isinstance(data, dict) else []
    out = []
    for r in items:
        doi = norm_doi(r.get("doi"))
        auths = r.get("authorString") or ""
        first_a = auths.split(",")[0].strip() if auths else ""
        jinfo = (r.get("journalInfo") or {}).get("journal") or {}
        venue = jinfo.get("title") or r.get("journalTitle") or ""
        pmcid = r.get("pmcid") or ""
        pmid = str(r.get("pmid") or "")
        out.append({
            "source": "EuropePMC",
            "openalex_id": "",
            "pmid": pmid,
            "pmcid": pmcid,
            "doi": doi,
            "title": (r.get("title") or "").rstrip("."),
            "authors": auths,
            "first_author": first_a,
            "year": int(r["pubYear"]) if str(r.get("pubYear", "")).isdigit() else None,
            "venue": venue,
            "type": ", ".join(r.get("pubTypeList", {}).get("pubType", [])) if isinstance(r.get("pubTypeList"), dict) else "",
            "cited_by_count": r.get("citedByCount"),
            "is_oa": r.get("isOpenAccess") == "Y",
            "abstract": r.get("abstractText") or "",
            "url": f"https://europepmc.org/article/PMC/{pmcid}" if pmcid else (f"https://doi.org/{doi}" if doi else ""),
        })
    return out


def load_file(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return parse_pubmed(data)
    if isinstance(data, dict):
        if "hitCount" in data and "results" in data:
            return parse_europepmc(data)
        if "results" in data or "abstract_inverted_index" in data or "authorships" in data:
            return parse_openalex(data)
    return []


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: parse_lit.py <json_file> [<json_file> ...]")
        sys.exit(1)
    records: list[dict[str, Any]] = []
    for p in sys.argv[1:]:
        records.extend(load_file(Path(p)))
    seen: set[str] = set()
    deduped: list[dict[str, Any]] = []
    for r in records:
        key = r["doi"] if r["doi"] else r["title"].lower().strip()
        if not key or key in seen:
            continue
        seen.add(key)
        deduped.append(r)
    for i, r in enumerate(deduped, 1):
        abs_snip = (r["abstract"] or "").replace("\n", " ")[:220]
        print(f"[{i}] ({r['year']}) {r['first_author']} | {r['title']}")
        print(f"    Venue: {r['venue']} | Type: {r['type']} | Cited: {r['cited_by_count']} | OA: {r['is_oa']} | PMCID: {r['pmcid']} | PMID: {r['pmid']} | DOI: {r['doi']}")
        if abs_snip:
            print(f"    Abs: {abs_snip}...")


if __name__ == "__main__":
    main()
