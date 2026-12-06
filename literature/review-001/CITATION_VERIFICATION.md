# Citation Verification Audit — Literature Review 001

**Audited File:** `literature_review_001.md` (preserved **byte-for-byte unchanged**; all corrections live in `bibliography.json`, `bibliography.csv`, and this audit record)  
**Audit Basis:** Programmatic comparison against retrieved OpenAlex, PubMed, and Europe PMC API JSONs (`shortlist.json`) and the local scratch full-text inventory (`13` downloaded Europe PMC files).  
**Epistemic Status:** Automated agent metadata audit **only** — **NOT** independent human or ChatGPT primary-source verification. Independent review remains **pending**.

---

## 1. Summary of Programmatic Checks

| Check | Result | Notes |
| :--- | :--- | :--- |
| Total references (`R1`–`R52`) | **52 / 52 present** | 49 original research / conference papers; 3 reviews (`R10`, `R11`, `R33`) |
| DOIs verified in API JSONs | **52 / 52 (100%)** | Zero fabricated DOIs; zero orphan in-text citations |
| OA full texts consulted locally | **13** (`R12, R13, R14, R15, R25, R27, R31, R32, R35, R39, R40, R51, R52`) | Europe PMC plain text; **not** archived in Git due to copyright hygiene |
| Evidence-depth tag mismatches in original report | **1** (`R38`) | Table 5.2 labeled `R38` as `Full text (OA)`, but `PMC6263869` was not downloaded; metrics came from OpenAlex abstract |
| Critical co-author mismatches in original Section 10 | **8** (`R12, R13, R14, R25, R27, R31, R35, R39`) | Original Section 10 substituted/guessed co-authors when only `first_author` had been printed in the summary table; **corrected in `bibliography.json`/`csv`** |
| Minor author omission/order/truncation issues | **6** (`R15, R17, R32, R40, R51, R52`) | Omitted co-authors, swapped order, or `et al.` on ≤5-author papers; **corrected in `bibliography.json`/`csv`** |
| Empty-abstract entries in API JSONs | **5** (`R16, R22, R23, R24, R34`) | Title/year/venue/DOI verified (`R22, R23, R34` also checked via `search_web`); primary text not retrieved |
| Conference papers indexed under arXiv DOIs | **2** (`R45` ICLR 2023, `R47` MIDL 2024) | OpenAlex `doi` field carries `10.48550/arxiv.*`; proceedings links need independent check |

---

## 2. Critical Co-Author Discrepancies in Immutable Original `literature_review_001.md` Section 10

During original report generation, the execution model inspected a summary table containing `ref_id | year | first_author | venue | doi | url` and supplied co-author names from memory for eight entries (`R12, R13, R14, R25, R27, R31, R35, R39`). Those co-author names **do not match** the retrieved API metadata. Per archive rules, `literature_review_001.md` is preserved unchanged; exact API-verified author lists are recorded below and in `bibliography.json` / `bibliography.csv`.

| ID | DOI | Original Report Section 10 Authors (Unchanged) | Verified API Authors (`bibliography.json`) |
| :--- | :--- | :--- | :--- |
| `R12` | `10.1186/s13065-026-01784-3` | Algmaal SE, Darwish HW, Naguib IA, El-Houssini OM, Abd Elrahman MK, Yehia AM | Algmaal SE, Boltia SA, El Saharty YS, Ghoniem NS. |
| `R13` | `10.1186/s13065-024-01339-4` | Abbas AEF, Gamal M, Naguib IA, Alqahtani A, Abdelaleem EA, Abdelrahman MM, El-Kosasy AM | Ahmed Emad F. Abbas; Nahla A. Abdelshafi; Mohammed Gamal; Michael K. Halim; Basmat Amal M. Said; Ibrahim Ahmed Naguib; Mohmeed M. A. Mansour; Samir M. Morshedy et al. |
| `R14` | `10.1186/s13065-023-01095-x` | Abdel Rahman MA, El-Gindy A, Hassan WS, El-Henawee MM | Mona A. Abdel Rahman; Mohamed R. Elghobashy; Hala E. Zaazaa; Sally S. El‐Mosallamy |
| `R25` | `10.3390/molecules24071289` | Zhao Y, Wang H, Li Z, Zhang L | Yuhui Zhao; Jinlong Yu; Peng Shan; Ziheng Zhao; Xueying Jiang; Shuli Gao |
| `R27` | `10.3390/s26196110` | Serva L, Magrin L, Andrighetto I, Marchesini G | Serva L, Calore A, Segato S, Ferrari V, Rungchang S, Berzaghi P, Cozzi G. |
| `R31` | `10.3390/s25134008` | Chen J, Zhang W, Liu S, Li Y | Chen J, Ling J, Lei N, Li L. |
| `R35` | `10.3390/molecules27061900` | Solheim JH, Gentsch L, Kohler A | Johanne Heitmann Solheim; Boris Zimmermann; Valeria Tafintseva; Simona Dzurendová; Volha Shapaval; Achim Köhler |
| `R39` | `10.3390/s24113556` | Metzger K, Zhang W, et al. | Konrad Metzger; Frank Liebisch; Juan Manuel Herrera; Thomas Guillaume; Luca Bragazza |

---

## 3. Minor Author & Evidence-Depth Discrepancies

| ID | Issue Type | Original Report | Verified API / Local Inventory |
| :--- | :--- | :--- | :--- |
| `R15` | Author order | `Dinç E, Ertekin ZC, Ünal N` | `Erdal Dіnç; Nazangül Ünal; Zehra Ceren Ertekіn` |
| `R17` | Omitted co-author | `Olivieri AC` | `Alejandro César Olivieri; Romá Tauler` |
| `R32` | Indexing variant & truncation | `Hüpfl B / Mikulasek B, et al.` | `Hüpfl B, Umprecht A, Kozma B, Ettinger P, Spadiut O.` (OpenAlex indexes first author as `Bianca Mikulasek`) |
| `R38` | Evidence-depth tag | Table 5.2: `Full text (OA)` | `PMC6263869` was **not** downloaded; all numbers (`N=708`, `308/200/200`, `53–91%` RMSEP reduction) came from the retrieved OpenAlex abstract |
| `R40` | Truncation (5 authors) | `Penzel S, et al.` | `Penzel S, Mayer T, Borsdorf H, Rudolph M, Kanoun O.` |
| `R51` | Truncation (4 authors) | `Wilms T, et al.` | `Terrance Wilms; Fabian Schwenke; Rudibert King; Steffi Knorn` |
| `R52` | Truncation (2 authors) | `Andrews HB, et al.` | `Hunter B. Andrews; Luke R. Sadergaski` |

---

## 4. Next Verification Gate

1. **ChatGPT & Researcher:** Independently verify primary papers (especially `R1–R8` PFAS sensor arrays, `R12–R21` mixture studies, `R32` negative-transfer $R^2 = -37.08$ definition, and the 5 empty-abstract landmarks `R16, R22, R23, R24, R34`) before citing any quantitative claim in a manuscript or experimental design.
2. **Do not** cite `literature_review_001.md` Section 10 co-author strings for `R12, R13, R14, R25, R27, R31, R35, R39`; use `bibliography.json` / `bibliography.csv`.
