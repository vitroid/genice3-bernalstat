"""Programmatic bernalstat evaluation (no GenIce3 exporter required)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from bernalatlas import (
    evaluate_distribution,
    format_report,
    ideal_distribution,
    load_reference,
    load_statistics,
    make_canonicalizer,
)
from genice3.genice import GenIce3

from genice3_bernalstat.fragment_stats import count_patterns


def load_fragment(graph_path: Path, atlas_path: Path) -> tuple[str, tuple, dict, Any]:
    """Load BernalAtlas reference and ideal distribution."""
    loaded = load_reference(graph_path)
    name, edges = loaded[0], loaded[1]
    atlas_doc = load_statistics(atlas_path)
    ideal = ideal_distribution(atlas_doc)
    canonicalize = make_canonicalizer(edges, identify_mirror_images=False)
    return name, edges, ideal, canonicalize


def evaluate_bernalstat(
    genice: GenIce3,
    *,
    graph_path: Path,
    atlas_path: Path,
    mc_samples: int = 0,
    mc_seed: int | None = None,
) -> dict[str, Any]:
    """Observed histogram + metrics for the current ``genice.digraph``."""
    name, edges, ideal, canonicalize = load_fragment(graph_path, atlas_path)
    observed = count_patterns(genice, edges, canonicalize)
    metrics = evaluate_distribution(
        observed, ideal, mc_samples=mc_samples, mc_seed=mc_seed
    )
    return {
        "fragment": name,
        "edges": edges,
        "ideal": ideal,
        "observed": observed,
        "metrics": metrics,
    }


def format_bernalstat_report(result: dict[str, Any], *, header_prefix: str = "bernalstat") -> str:
    return format_report(
        result["observed"],
        result["ideal"],
        result["fragment"],
        result["metrics"],
        header_prefix=header_prefix,
    )


def write_bernalstat_log(
    path: Path,
    result: dict[str, Any],
    *,
    header_prefix: str = "bernalstat",
    extra_header: str = "",
) -> None:
    text = format_bernalstat_report(result, header_prefix=header_prefix)
    if extra_header:
        text = extra_header + text
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
