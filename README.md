# genice3-bernalstat

GenIce3 exporter: compare in-crystal fragment hydrogen-bond orientation statistics
with BernalAtlas ideal distributions.

Design notes: **[DESIGN.md](DESIGN.md)**. BernalAtlas integration: `../BernalAtlas/GENICE.md`.

## Install

```bash
pip install -e ../BernalAtlas
pip install -e .
# Register GenIce3 exporters (thin re-exports):
pip install -e ../genice3-validate
```

## Code entry points

- `genice3_bernalstat/exporter/bernalstat.py`
  - **`extract_fragment_embeddings`**: core enumeration
  - `count_patterns`, `dump` / `dumps`: output helpers
- `genice3_bernalstat/fragment_stats.py` / `bernalstat_eval.py`: shared evaluation helpers

## CLI (via genice3-validate)

```bash
genice3 1h -r 8 8 8 -e bernalstat :atlas ../BernalAtlas/data/wurtzitane.json \
  :graph ../BernalAtlas/graphs/wurtzitane.yaml
```

Exporter names registered by [genice3-validate](https://github.com/vitroid/genice3-validate)
include `bernalstat` (and other validators such as `frt`).
