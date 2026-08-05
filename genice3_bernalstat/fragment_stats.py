"""VF2 fragment embedding and observed histogram (shared by exporter and scripts)."""

from __future__ import annotations

from collections import defaultdict
from logging import getLogger
from typing import Any, Iterator

import igraph as ig
import networkx as nx
from bernalatlas import orientation_bits
from genice3.genice import GenIce3

logger = getLogger("genice3_bernalstat.fragment_stats")


def _nx_to_igraph(graph: nx.Graph) -> tuple[ig.Graph, list[Any]]:
    nodes = sorted(graph.nodes())
    index = {n: i for i, n in enumerate(nodes)}
    edges = [(index[u], index[v]) for u, v in graph.edges()]
    return ig.Graph(n=len(nodes), edges=edges, directed=False), nodes


def _reference_pattern_igraph(
    reference_edges: tuple[tuple[int, int], ...],
) -> ig.Graph:
    if not reference_edges:
        return ig.Graph(n=0, directed=False)
    n = max(max(u, v) for u, v in reference_edges) + 1
    return ig.Graph(n=n, edges=list(reference_edges), directed=False)


def _edge_embedding_from_node_map(
    node_map: dict[Any, Any],
    reference_edges: tuple[tuple[int, int], ...],
) -> dict[int, tuple[int, int]]:
    ref_to_cage = {ref: cage for cage, ref in node_map.items()}
    return {
        i: (ref_to_cage[u_ref], ref_to_cage[v_ref])
        for i, (u_ref, v_ref) in enumerate(reference_edges)
    }


def extract_fragment_embeddings(
    genice: GenIce3,
    reference_edges: tuple[tuple[int, int], ...],
    **options: Any,
) -> Iterator[dict[int, tuple[int, int]]]:
    pattern = _reference_pattern_igraph(reference_edges)
    host, host_nodes = _nx_to_igraph(genice.graph)

    if pattern.vcount() == 0:
        return

    maps = host.get_subisomorphisms_vf2(pattern)
    seen_node_sets: set[frozenset[Any]] = set()
    n_unique = 0

    for iso in maps:
        host_vertices = frozenset(
            host_nodes[iso[ref_v]] for ref_v in range(pattern.vcount())
        )
        if host_vertices in seen_node_sets:
            continue
        seen_node_sets.add(host_vertices)

        node_map = {host_nodes[iso[ref_v]]: ref_v for ref_v in range(pattern.vcount())}
        n_unique += 1
        yield _edge_embedding_from_node_map(node_map, reference_edges)

    logger.info(
        "bernalstat: pattern |V|=%d |E|=%d, host |V|=%d, "
        "%d raw embeddings -> %d unique (by vertex set)",
        pattern.vcount(),
        pattern.ecount(),
        host.vcount(),
        len(maps),
        n_unique,
    )


def count_patterns(
    genice: GenIce3,
    reference_edges: tuple[tuple[int, int], ...],
    canonicalize,
    **options: Any,
) -> dict[int, int]:
    counts: dict[int, int] = defaultdict(int)
    digraph = genice.digraph
    for embedding in extract_fragment_embeddings(genice, reference_edges, **options):
        bits = orientation_bits(embedding, reference_edges, digraph)
        cid = canonicalize(bits)
        counts[cid] += 1
    return dict(counts)
