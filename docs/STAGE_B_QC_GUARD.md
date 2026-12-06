# Stage B QC guard preparation

**Status** — synthetic-fixture implementation for scientific and technical
review in a draft PR. Codex owns Issue #53. The Researcher and ChatGPT review. D-030 accepts
the documentary Stage A findings. The 205-record Stage B proposal still needs
a separate researcher decision. [Issue #53](https://github.com/batuzunoglu/scientific-experiment-selection/issues/53) ·
[Stage A review](https://github.com/batuzunoglu/scientific-experiment-selection/pull/51#pullrequestreview-6200948884) ·
[Proposed scope and denominators](DATASET_FEASIBILITY_AUDIT.md#proposed-stage-b-spectrum-qc-for-separate-approval)

## Approval and provenance contract

The fixture-tested entry point is
`run_stage_b(root, manifest_bytes, provenance_bytes, *, approval=None, proof=b"", verify_approval=None)`
in `scripts.stage_b_qc_guard`. It denies access by default. There is no CLI,
configured verifier, real approval proof or automatic discovery of files.

A future trusted caller would first reproduce and review exact membership
from the pinned Stage A metadata under appropriate authority. The archived
manifest uses the existing Stage A structure. A separate private provenance
document has these keys:

| Key | Required content |
| --- | --- |
| `archive_revision` | Pinned controlled archive commit ID (40 lowercase hex characters). |
| `reconciliation_revision`, `reconciliation_sha256` | Pinned reconciliation commit and SHA-256 reference. The future reviewer establishes correspondence with the source, while this wrapper authenticates the supplied provenance bytes. |
| `exp4_single_component` | Six distinct Exp4 nominal group IDs, keyed by the six Exp3 species at 10 ppm. The Stage A manifest retains nominal groups without recipe vectors. The separately pinned mapping comes from pre-reviewed metadata and supplies no new chemical verification. |
| `blank_matches` | Empty for the current 0/12 evidence state. A later separately reviewed entry must name an eligible acquisition condition and, for each of Exp3 and Exp5, its registered reagent-blank condition plus formulation, lot, timing and matched-preparation references. |

`StageBApproval.signing_bytes()` serializes the versioned purpose, exact
absolute archive-root string, SHA-256 of exact manifest bytes, SHA-256 of
exact provenance bytes and the explicit access-model string. A verifier
provided by trusted integration code must authenticate those canonical
bytes against the Researcher's proof and return Boolean true. Claim fields
and proof alone carry no authority. An approver may require expiry or
revocation checks in the verifier. This preparation supplies no identity
provider, signing keys, token issuer, replay policy or approval for real use.

## Access semantics for separate researcher approval

1. Authenticate the claim and compare both exact byte digests before archive
   I/O. Reject duplicate JSON keys and structural errors. Validate file,
   experiment, category, row, role, exclusion, group and review counts,
   the exact worksheet and the well/column relationship. Count agreement
   comes after digest equality. It cannot authorize a membership substitution.
2. Open the exact approved absolute root with descriptor-relative traversal on
   a supporting POSIX platform. Reject traversal, symlinks in the root chain
   or any relative component, and non-regular archive files. Read each
   approved workbook once and verify its digest. Parse the same in-memory
   snapshot. All four digests must pass before any workbook is interpreted.
3. Preflight all four workbook structures, then validate all four wavelength
   grids before decoding any selected well. Resolve the approved worksheet,
   reject aliased members, and verify selected column headers, selected
   coordinates, types and payload presence. Resolve only referenced well
   headers in shared-string storage. Reject nonfinite or nonnumeric selected
   values and grid mismatch. An integrity failure aborts the run with a
   redacted error and no partial diagnostic output.
4. The whole authorized workbook is read into memory and hashed, including
   bytes for excluded columns within it. XML traversal can encounter those
   columns' structure and text. The decoder selects coordinates before
   extracting numeric payloads and converts only the wavelength column
   and authorized well cells. Exp5 fixed-evaluator numeric values never
   enter the summaries. Exp6 and Exp8 files are outside this proposed
   archive-read scope. The Researcher must explicitly approve this
   whole-file versus selected-decoding distinction before any real access.

The guard assumes a trusted caller and authenticated verifier. It is an
execution boundary for this workflow, with no operating-system sandbox claim.
The full-file hash checks bytes and the approved path binding. It does not
establish physical sample identity or independent preparations. The wrapper
does not regenerate a real approved manifest from sources or independently
validate physical evidence. This entire implementation was exercised with
fabricated files, approval claims, proofs, metadata and arrays only.

## Diagnostic implementation

For the 176-point grid `λ[j] = 350 + 2j` nm, `j = 0,…,175`, use raw RMS
`d(x,y) = sqrt(sum((x[j]−y[j])²)/176)`. The nominal group center
`m[j] = median_i(x_i[j])` gives signed area
`2 × sum((m[j]+m[j+1])/2, j=0..174)` in recorded absorbance units × nm,
and long-wavelength mean `sum(m[j], j=150..175)/26` in recorded absorbance
units. The endpoint indices preserve the entire signed 350–700 nm scale
and include both 650 and 700 nm. Within-group summaries give equal weight
to each defined group median and also report the range of technical distances.
A group with fewer than two retained wells has no repeatability estimate.

Full-scope and include-only views retain the archived review flags. For each
group, report expected and observed technical-pair totals from `C(n,2)`,
valid group counts, signed area and baseline summaries. Pairwise contrasts
use the nominal denominators **45, 18, 12, 6 and 253** from Stage A and show
both groups' within-group spread beside the raw center distances. Sensitivity
changes are include-only minus full on jointly valid pairs or groups. The
three cross-plate mixture comparisons have zero matched recipes per the
documentary audit. The implementation emits no cross-plate mixture distance.

For the Exp3/Exp5 acquisition pairs, report `d(Δs,0)` on raw sample center
shifts. `d(Δs,Δb)` uses include-status reagent-blank medians and is undefined
without the approved references on both plates. A same-pairs raw comparator
appears alongside any supported residuals. The recorded current evidence has
**0 of 12** supported pairs. A fabricated positive test exercises the formula
only. Reagent and water groups have separate descriptive summaries. Reused
groups, technical aliquots and shared blank vectors induce dependence.
No inferential test, blank correction, threshold, transformation, relabeling
or model fitting follows from these diagnostics.

The returned report contains aggregate counts and descriptive metrics. It
carries no per-well assignments, raw arrays, group center vectors, paths,
file digests or evidence-reference strings. A future public release would
still require separate disclosure review. The test suite does not assess
compatibility with real exports, resolve recipe evidence or verify blank lots.

## Verification commands

From the isolated worktree root with Python 3.13.13 and the standard library:

```bash
python3 -m unittest discover -s tests -p 'test_stage_b_qc_*.py' -v
python3 -m unittest discover -s tests -p test_audit_dataset_feasibility.py -v
python3 -m unittest discover -s tests -p test_reconcile_stage_a_followup.py -v
python3 -m unittest discover -s tests -p test_research_notebook_gate.py -q
git diff --check
```

The full scientific suite can fit benchmark models and was outside this
assignment. GitHub's historical synthetic-logistic CI attempt failed and its
rerun passed. Neither was rerun or modified in Issue #53. [Attempt 1](https://github.com/batuzunoglu/scientific-experiment-selection/actions/runs/47486852913/attempts/1) ·
[Successful rerun](https://github.com/batuzunoglu/scientific-experiment-selection/actions/runs/47486852913)

## Review files

- Guard and diagnostics in `scripts/stage_b_qc_guard.py` and
  `scripts/stage_b_qc_diagnostics.py`. Selected worksheet preflight in
  `scripts/stage_b_qc_scope.py`.
- Fabricated fixtures in `tests/test_stage_b_qc_guard.py`,
  `tests/test_stage_b_qc_diagnostics.py` and `tests/test_stage_b_qc_scope.py`.
- This implementation record and updates to `docs/RESEARCH_LAB_NOTEBOOK.md`,
  `docs/HANDOFF.md`, `docs/EXPERIMENT_TEMPLATE.md`, `docs/CURRENT_STATE.md`
  and `docs/NOTEBOOK_INDEX.md`.

The next action is scientific and technical review. This draft integration
leaves approval for real access and the whole-workbook access model at a
separate researcher gate. [Integration brief](https://github.com/batuzunoglu/scientific-experiment-selection/issues/53#issuecomment-7450914330)
