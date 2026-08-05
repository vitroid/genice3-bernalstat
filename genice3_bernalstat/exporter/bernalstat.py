# coding: utf-8
"""
GenIce3 exporter: compare fragment orientation histograms to BernalAtlas ideals.

Fragment enumeration uses igraph VF2 subgraph isomorphism on ``genice.graph``.

Usage (after implementation):
    genice3 -Y config.yaml   # exporter: bernalstat in YAML
    # or programmatically via genice3.plugin.Exporter("bernalstat")

Options (planned):
    graph=PATH       BernalAtlas graph YAML (e.g. graphs/wurtzitane.yaml)
    atlas=PATH       Precomputed statistics JSON (e.g. data/wurtzitane.json)
"""

from __future__ import annotations

import sys
from io import TextIOWrapper
from pathlib import Path
from typing import Any, Tuple

from genice3.genice import GenIce3

from genice3_bernalstat.bernalstat_eval import evaluate_bernalstat, format_bernalstat_report
from genice3_bernalstat.fragment_stats import count_patterns, extract_fragment_embeddings

__all__ = ["count_patterns", "extract_fragment_embeddings", "dump", "dumps", "parse_options", "desc"]


def _scalar(v: Any) -> Any:
    while isinstance(v, (list, tuple)) and len(v) == 1:
        v = v[0]
    return v


def parse_options(options: dict[str, Any]) -> Tuple[dict[str, Any], dict[str, Any]]:
    """Parse sub-options for CLI ``-e bernalstat :graph PATH :atlas PATH``."""
    processed: dict[str, Any] = {}
    unprocessed = dict(options)
    for key in ("graph", "spec", "atlas", "json"):
        if key in unprocessed:
            processed[key] = _scalar(unprocessed.pop(key))
    if "mc" in unprocessed:
        processed["mc_samples"] = int(_scalar(unprocessed.pop("mc")))
    if "seed" in unprocessed:
        processed["mc_seed"] = int(_scalar(unprocessed.pop("seed")))
    return processed, unprocessed


desc = {
    "ref": {
        "ringstat": "GenIce2 genice2/formats/_ringstat.py (six-member ring statistics)",
        "bernalatlas": "BernalAtlas: exact ideal distributions for fixed fragments",
    },
    "brief": "Fragment bond-orientation statistics vs BernalAtlas ideal distribution.",
    "suboptions": (
        "graph: BernalAtlas graph YAML; atlas: statistics JSON; "
        "mc: Monte Carlo replicates (default 1000, 0=off); seed: MC RNG seed."
    ),
    "usage": __doc__,
}


def _resolve_paths(options: dict[str, Any]) -> tuple[Path, Path]:
    graph = options.get("graph") or options.get("spec")
    atlas = options.get("atlas") or options.get("json")
    if not graph or not atlas:
        raise ValueError(
            "bernalstat requires options graph= (YAML) and atlas= (JSON), "
            f"got keys: {sorted(options)}"
        )
    return Path(graph), Path(atlas)


def dumps(genice: GenIce3, **options: Any) -> str:
    spec_path, atlas_path = _resolve_paths(options)
    mc_samples = int(options.get("mc_samples", 1000))
    mc_seed = options.get("mc_seed")
    if mc_seed is not None:
        mc_seed = int(mc_seed)
    result = evaluate_bernalstat(
        genice,
        graph_path=spec_path,
        atlas_path=atlas_path,
        mc_samples=mc_samples,
        mc_seed=mc_seed,
    )
    metrics = result["metrics"]
    if metrics.get("mc"):
        metrics["mc"]["n_samples"] = mc_samples
    return format_bernalstat_report(result)


def dump(genice: GenIce3, file: TextIOWrapper = sys.stdout, **options: Any) -> None:
    file.write(dumps(genice, **options))
