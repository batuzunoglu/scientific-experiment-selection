# Search Methods, Runnable Commands & Artifact Inventory — Literature Review 001

- **Initial Search Window (UTC):** `2026-12-04T03:19:21Z` to `2026-12-04T03:35:06Z`
- **Primary-Source Verification Window (UTC):** `2026-12-06T03:11:52Z` to `2026-12-06T03:30:00Z`

---

## 1. Runnable CLI Commands & Exact Queries

All API queries were executed using the `scientific-literature` plugin CLI wrappers (`openalex_cli.py`, `pubmed_api.py`, `europepmc_api.py`) via `uv run` in keyless mode.

### 1.1 OpenAlex Queries (`openalex_cli.py`)
Base invocation:
```bash
SEL="id,doi,display_name,publication_year,type,cited_by_count,authorships,primary_location,open_access,abstract_inverted_index,ids"
uv run openalex_cli.py filter works --search "<QUERY>" --filter "<FILTER>" --select "$SEL" --per-page <N> > <OUT.json>
```

| ID | Query (`--search`) | Filter (`--filter`) | Per-Page / Sort | Total Hits (`meta.count`) | Returned |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `t1_oa1` | `"PFAS UV-Vis spectroscopy chemometrics classification"` | `type:article,is_retracted:false` | 15 | 42 | 15 |
| `t1_oa2` | `"PFAS colorimetric sensor array discrimination PCA LDA UV-Vis"` | `type:article,is_retracted:false` | 15 | 1 | 1 |
| `t1_oa3` | `"perfluoroalkyl substances UV visible spectroscopy machine learning mixture"` | `type:article,is_retracted:false` | 15 | 62 | 15 |
| `t2_oa1` | `"UV-Vis spectroscopy chemical mixtures MCR-ALS PLS quantification"` | `type:article,is_retracted:false` | 15 | 128 | 15 |
| `t2_oa2` | `"multivariate curve resolution alternating least squares mixtures spectroscopy rotational ambiguity"` | `type:article,is_retracted:false` | 10 (`cited_by_count:desc`) | 248 | 10 |
| `t2_oa3` | `"UV-Vis spectral mixture identification quantification machine learning CNN PLS"` | `type:article,is_retracted:false` | 15 | 132 | 15 |
| `land_mcr_tauler` | `"Multivariate curve resolution alternating least squares Tauler 1995"` | `type:article,is_retracted:false` | 5 | 601 | 5 |
| `t3_oa1` | `"piecewise direct standardization calibration transfer spectroscopy Wang Kowalski"` | `type:article,is_retracted:false` | 8 | 84 | 8 |
| `t3_oa2` | `"external parameter orthogonalization spectroscopy Roger Bellon-Maurel"` | `type:article,is_retracted:false` | 8 | 116 | 8 |
| `t3_oa3` | `"dynamic orthogonal projection calibration transfer spectroscopy Zeaiter"` | `type:article,is_retracted:false` | 8 | 26 | 8 |
| `t3_oa4` | `"extended multiplicative signal correction EMSC Martens spectroscopy"` | `type:article,is_retracted:false` | 8 | 316 | 8 |
| `t3_oa5` | `"calibration transfer batch shift correction UV-Vis NIR spectroscopy domain adaptation"` | `type:article,is_retracted:false` | 15 | 43 | 15 |
| `t3_oa6` | `"standard-free calibration transfer spectroscopy transfer component analysis deep learning"` | `type:article,is_retracted:false` | 15 | 10,427 | 15 |
| `t4_oa1` | `"\"blank-informed\" spectroscopy model adaptation"` | `type:article,is_retracted:false` | 10 | 1 (0 relevant) | 1 |
| `t4_oa2` | `"blank spectra calibration transfer model adaptation drift correction spectroscopy"` | `type:article,is_retracted:false` | 15 | 196 | 15 |
| `t4_oa3` | `"EMSC interferent spectra background blank correction spectroscopy"` | `type:article,is_retracted:false` | 12 | 5 | 5 |
| `t4_oa4` | `"repeatability file unspiked matrix blank samples EPO GLSW drift correction spectroscopy"` | `type:article,is_retracted:false` | 12 | 0 | 0 |
| `t5_oa1` | `"active domain adaptation distribution shift uncertainty sampling"` | `is_retracted:false` | 15 | 161,977 | 15 |
| `t5_oa2` | `"importance weighted active learning covariate shift Beygelzimer"` | `is_retracted:false` | 10 | 360 | 10 |
| `t5_oa3` | `"active learning fails random sampling cold start benchmark"` | `is_retracted:false` | 10 | 24,124 | 10 |
| `t5_oa4` | `"active learning calibration transfer spectroscopy sample selection"` | `type:article,is_retracted:false` | 15 | 10,043 | 15 |
| `t5_oa5` | `"Kennard-Stone SPXY D-optimal active learning spectroscopy small dataset"` | `type:article,is_retracted:false` | 12 | 19 | 12 |

Singleton `get works` commands (`--select` with `biblio,primary_location,best_oa_location,open_access,ids`):
```bash
uv run openalex_cli.py get works "https://doi.org/<DOI>" --select "$SEL"
```
Executed for DOIs: `10.1021/ac00023a016`, `10.1016/S0169-7439(03)00051-0`, `10.1016/0731-7085(91)80188-F`, `10.1016/j.chemolab.2020.103975`, `10.1109/wacv45572.2020.9093390`, `10.1109/iccv48922.2021.00839`, `10.1609/aaai.v36i8.20850`, `10.48550/arxiv.2302.13824`, `10.1609/aaai.v29i1.9609`, `10.48550/arxiv.2210.02442`, `10.52202/079017-2009`, `10.1109/tsmcc.2012.2220963`, `10.3390/drones6030073` (plus `10.1016/0169-7439(95)00039-9` which resolved to Hopke 1995 and was excluded).

### 1.2 NCBI PubMed Queries (`pubmed_api.py`)
```bash
uv run pubmed_api.py <ids.json> search_pubmed '<QUERY>' --max_results <N>
uv run pubmed_api.py <abs.json> fetch_article_abstracts "<COMMA_SEPARATED_PMIDS>"
```

| ID | Exact Query | Hits |
| :--- | :--- | :---: |
| `t1_pm` | `(PFAS[tiab] OR "per- and polyfluoroalkyl"[tiab] OR PFOA[tiab] OR PFOS[tiab]) AND ("UV-Vis"[tiab] OR "UV-visible"[tiab] OR ultraviolet[tiab] OR colorimetric[tiab]) AND (chemometrics[tiab] OR "machine learning"[tiab] OR classification[tiab] OR "sensor array"[tiab] OR "multiclass"[tiab] OR discrimination[tiab])` | 3 |
| `t1_pm2` | `(PFAS[tiab] OR "perfluoroalkyl"[tiab] OR PFOA[tiab] OR PFOS[tiab]) AND ("sensor array"[tiab] OR "colorimetric"[tiab] OR "UV-Vis"[tiab] OR "absorbance"[tiab]) AND ("LDA"[tiab] OR "PCA"[tiab] OR "discrimination"[tiab] OR "classification"[tiab] OR "PLS"[tiab])` | 9 |
| `t1_pm3` | `(PFAS[tiab] OR PFOA[tiab] OR PFOS[tiab]) AND (colorimetric[tiab] OR "UV-Vis"[tiab] OR "gold nanoparticle"[tiab] OR "gold nanoparticles"[tiab] OR "dye"[tiab]) AND (array[tiab] OR discrimination[tiab] OR "PCA"[tiab] OR "LDA"[tiab] OR classification[tiab] OR detection[tiab])` | 20 |
| `t4_pm` | `("blank-informed"[tiab] OR "blank spectra"[tiab] OR "blank spectrum"[tiab] OR "solvent blank"[tiab]) AND (spectroscopy[tiab] OR chemometrics[tiab]) AND ("calibration transfer"[tiab] OR "adaptation"[tiab] OR "drift"[tiab] OR "batch"[tiab] OR "correction"[tiab])` | 1 (0 relevant) |
| `pm_r16_r34` | Direct `fetch_article_abstracts "19925913,1790182"` | 2 |

### 1.3 Europe PMC Queries (`europepmc_api.py`)
```bash
uv run europepmc_api.py search '<QUERY>' --max_results <N> --output <OUT.json>
uv run europepmc_api.py get_fulltext <PMCID> --output <PMCID.txt>
```

| ID | Exact Query (`OPEN_ACCESS:y` appended by script) | Total `hitCount` | Returned |
| :--- | :--- | :---: | :---: |
| `t1_epmc` | `("PFAS" OR "perfluoroalkyl") AND ("UV-Vis" OR "colorimetric" OR "absorbance") AND ("sensor array" OR "chemometrics" OR "PCA" OR "LDA" OR "PLS-DA" OR "machine learning")` | 263 | 15 |
| `t2_epmc` | `("UV-Vis" OR "UV-visible") AND ("mixture" OR "multicomponent") AND ("chemometrics" OR "MCR-ALS" OR "PLS" OR "neural network" OR "CNN") AND ("quantification" OR "identification")` | 2,616 | 15 |
| `t3_epmc` | `("calibration transfer" OR "batch shift" OR "instrument drift") AND ("spectroscopy") AND ("chemometrics" OR "domain adaptation" OR "transfer learning" OR "EPO" OR "PDS")` | 200 | 15 |
| `t4_epmc` | `("blank" OR "background spectrum" OR "reference spectrum") AND ("drift" OR "calibration transfer" OR "orthogonalization" OR "EMSC") AND ("spectroscopy" OR "UV-Vis")` | 3,690 | 15 |
| `t4_epmc_exact` | `"blank-informed" AND ("spectroscopy" OR "chemometrics" OR "calibration")` | 10 (0 relevant) | 5 |
| `t5_epmc` | `("active learning" OR "Bayesian experimental design") AND ("spectroscopy" OR "chemometrics" OR "chemical") AND ("distribution shift" OR "transfer" OR "cost")` | 2,756 | 15 |

### 1.4 Locally Consulted OA Full Texts (`16` PMCIDs)
`PMC6263869` (`R38`), `PMC6480669` (`R25`), `PMC8948808` (`R35`), `PMC9261852` (`R15`), `PMC10702036` (`R14`), `PMC11175048` (`R39`), `PMC11580349` (`R13`), `PMC11590107` (`R52`), `PMC12112573` (`R19`), `PMC12251653` (`R31`), `PMC12656620` (`R40`), `PMC12810368` (`R9`), `PMC13085295` (`R12`), `PMC13582229` (`R32`), `PMC13582237` (`R51`), `PMC13667566` (`R27`).

---

## 2. Explicit Inventory of Excluded / Unavailable Artifacts
- **Raw API JSON snapshots & downloaded OA full-text `.txt` files:** Excluded from this public repository for copyright hygiene and repository size limits (`Unavailable in public repo`). The recorded commands document retrieval. Current API results may differ from historical snapshots.
- **Empty-abstract paywalled landmarks (`R22, R23`):** Full abstracts and full texts unavailable in public APIs (`metadata_only_paywalled`).
