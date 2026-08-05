# genice3-bernalstat — design notes (source of truth)

This file is the **canonical design and discussion document** for the GenIce integration side. Background on BernalAtlas is in `../BernalAtlas/GENICE.md`, which links here.

## Purpose

Verify whether orientation-pattern frequencies for a fixed fragment (local directed subgraph, e.g. wurtzitane) in huge GenIce3-generated ice structures are close to the ideal distribution computed exactly by **BernalAtlas** (`data/*.json` `weight_fraction`). Homogeneous hydrogen-disordered ice → dKL ≈ 0; ordered ice → large. A fragment generalization of GenIce2 `_ringstat` (six-member rings).

## Ideal distribution counting (lineage)

- **Question**: Does a local fragment in a simulation structure deviate from the reference distribution when the fragment is isolated under ice rules (validation)?
- **Convention**: Enumerate all legal orientations → isomorphism classes under vertex automorphisms → weight `freq = mult × 2^flow_nodes` (same form as GenIce2 ringstat `symmetry × freedom`). Six-member ring: $K=9$ classes, total weight 730 (\(3^6+1\)). Bit strings such as `001101` and `001011` are distinct classes. An earlier GenIce-core manuscript note of $K=8$ was incorrect.
- BernalAtlas is the **fragment generalization** of that convention.

## Repository split

| Repository | Role |
| ---------- | ---- |
| **BernalAtlas** | Precompute ideal distributions on isolated fragments (`stat.py compute`) |
| **genice3-bernalstat** (this repo) | Fragment extract, histogram, compare to ideal |
| **genice3-validate** | Validation-exporter suite; registers exporters (e.g. `bernalstat`, `frt`) as entry points / thin re-exports |

## Names

- Exporter: **`bernalstat`**
- Package: **`genice3-bernalstat`**

## Reference implementations

- GenIce2 ring statistics: `../GenIce2/genice2/formats/_ringstat.py`
- GenIce3 exporter example: `../GenIce3/genice3/exporter/_pol.py`
- External plugin registration: `../genice3-py3dmol/pyproject.toml` `[project.entry-points."genice3_exporter"]`
- Example ideal distribution: `../BernalAtlas/data/wurtzitane.json` (272 patterns; edge order from `graphs/wurtzitane.yaml`)

## Implementation notes (easy to forget)

1. **Edge order**: Observation bit strings must match BernalAtlas YAML `edges` order (`orientation_bits`).
2. **canonical_id**: Count after BernalAtlas symmetry normalization, not raw bits (connect to `bernalatlas` API when ready).
3. **Enumeration**: Subgraph isomorphism, not cycles only (wurtzitane: 12 vertices, 15 edges). `extract_fragment_embeddings` is the core.
4. **Double counting**: Deduplicate embeddings by vertex set (analogous to `_ringstat` `encode`).
5. **Metrics**: `dKL_bits` (same as `_ringstat`), TV, optional MC null from `P_ideal` (p_upper, percentile). CLI: `:mc N`, `:seed S`.

## Package layout

- `genice3_bernalstat/exporter/bernalstat.py` — GenIce3 exporter
- `genice3_bernalstat/fragment_stats.py` — VF2 embeddings + observed histogram
- `genice3_bernalstat/bernalstat_eval.py` — load ideal distribution, metrics, report

## Local development

```bash
pip install -e ../BernalAtlas
pip install -e .
pip install -e ../genice3-validate
```

If `bernalatlas` is not installed, a temporary fallback imports `stat` from `PYTHONPATH=../BernalAtlas`.

## For Cursor / agents

In a new chat, open **this file** and ask to read DESIGN.md and `bernalstat.py` to restore context. BernalAtlas links here from `GENICE.md`.

## 6-cycle transfer-matrix note

For the six-membered ring, the total weight
\[
\sum_c freq(c) = 3^6 + 1 = 730
\]
can be derived by a transfer matrix. Let bond states along the cycle be \(+\) or \(-\) relative to the ring direction, and define local weights at each vertex as:
- \(T_{+,+}=T_{-,-}=2\) (flow-node case),
- \(T_{+,-}=T_{-,+}=1\) (non-flow case).

Then
\[
T=\begin{pmatrix}
2 & 1 \\
1 & 2
\end{pmatrix},
\]
with eigenvalues \(\lambda_1=3\), \(\lambda_2=1\). Under periodic closure of the 6-cycle:
\[
\mathrm{Tr}(T^6)=\lambda_1^6+\lambda_2^6=3^6+1^6=730.
\]

Interpretation: \(3^6\) is the dominant local freedom term and \(+1\) is a topological correction from cycle closure. This is specific to simple cycles and does not directly generalize to arbitrary fragment topologies.
