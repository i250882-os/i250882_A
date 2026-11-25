"""CS1005 Discrete Structures — Fall 2026

GROUP PARAMETERS (four members, Section A; roll digits 0939 + 0680 + 0794 + 0882)
R = 3295 | top-20 departments = [14, 4, 7, 21, 1, 10, 17, 0, 15, 11, 19, 13, 16, 36, 5, 9, 8, 22, 37, 20]
Pair index = 65 = (3, 15) | departments A/B = 21/9
Random networks = 29 | swaps per network = 6 × that department's edge count | seed = 3295

Supply --r 3295 when running. Parameters are recalculated from the source data,
printed before analysis, and saved in results.json.
"""
from __future__ import annotations

import argparse
import gzip
import itertools
import json
import math
import random
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
EDGE_URL = "https://snap.stanford.edu/data/email-Eu-core.txt.gz"
LABEL_URL = "https://snap.stanford.edu/data/email-Eu-core-department-labels.txt.gz"
CLASS_CODES = (3, 6, 7, 10, 11, 15, 21, 23, 25, 27, 30, 31, 63)
PERMUTATIONS = tuple(itertools.permutations(range(3)))
BIT_EDGES = ((0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1))


def fetch(url: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {url}")
    urllib.request.urlretrieve(url, path)


def read_pairs(path: Path) -> list[tuple[int, int]]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as f:
        return [tuple(map(int, line.split())) for line in f if line.strip() and not line.startswith("#")]


def load_data() -> tuple[set[tuple[int, int]], dict[int, int]]:
    edge_path, label_path = DATA / "email-Eu-core.txt.gz", DATA / "email-Eu-core-department-labels.txt.gz"
    if not edge_path.exists(): fetch(EDGE_URL, edge_path)
    if not label_path.exists(): fetch(LABEL_URL, label_path)
    # Set deduplicates parallel edges; u != v removes self-loops.
    edges = {(u, v) for u, v in read_pairs(edge_path) if u != v}
    labels = dict(read_pairs(label_path))
    return edges, labels


def derive_parameters(r: int, edges: set[tuple[int, int]], labels: dict[int, int]) -> dict:
    counts = Counter()
    for u, v in edges:
        if u in labels and v in labels and labels[u] == labels[v]: counts[labels[u]] += 1
    top = sorted(counts, key=lambda d: (-counts[d], d))[:20]
    pairs = list(itertools.combinations(range(20), 2))
    i, j = pairs[r % 190]
    edge_count = sum(1 for u, v in edges if labels.get(u) == top[i] and labels.get(v) == top[i])
    edge_count_b = sum(1 for u, v in edges if labels.get(u) == top[j] and labels.get(v) == top[j])
    return {"R": r, "top20": top, "pair_index": r % 190, "pair_indices": [i, j],
            "department_A": top[i], "department_B": top[j], "random_networks": 20 + r % 31,
            "swap_multiplier": 5 + r % 6, "seed": r,
            "edges_A": edge_count, "edges_B": edge_count_b}


def induced_graph(department: int, labels: dict[int, int], edges: set[tuple[int, int]]):
    nodes = {n for n, d in labels.items() if d == department}
    return nodes, {(u, v) for u, v in edges if u in nodes and v in nodes}


def canonical_code(a: int, b: int, c: int, edges: set[tuple[int, int]]) -> int:
    node = (a, b, c)
    best = 64
    for order in PERMUTATIONS:
        mapped = {node[i]: j for j, i in enumerate(order)}
        code = 0
        for bit, (x, y) in enumerate(BIT_EDGES):
            if (node[order[x]], node[order[y]]) in edges: code |= 1 << bit
        best = min(best, code)
    return best


def triad_class(a: int, b: int, c: int, edges: set[tuple[int, int]]) -> int:
    """Return class 1–13; caller supplies a connected 3-node set.

    Hand example: edges {(0,1),(0,2)} encode 0b000011 = 3. Relabelling cannot
    produce a smaller connected code, so the canonical code is 3, Class 1.
    """
    code = canonical_code(a, b, c, edges)
    try: return CLASS_CODES.index(code) + 1
    except ValueError: raise ValueError(f"Triad is disconnected or invalid (canonical code {code})")


def triad_census(nodes: set[int], edges: set[tuple[int, int]]) -> list[int]:
    # Undirected adjacency supports connected-triad generation. A connected
    # triple has a node adjacent to both others; a set ensures one count only.
    adj = {n: set() for n in nodes}
    for u, v in edges: adj[u].add(v); adj[v].add(u)
    triples = set()
    for center, neighbors in adj.items():
        for x, y in itertools.combinations(neighbors, 2): triples.add(tuple(sorted((center, x, y))))
    counts = [0] * 13
    for a, b, c in triples: counts[triad_class(a, b, c, edges) - 1] += 1
    return counts


def degrees(nodes: set[int], edges: set[tuple[int, int]]) -> tuple[dict[int, int], dict[int, int]]:
    incoming, outgoing = {n: 0 for n in nodes}, {n: 0 for n in nodes}
    for u, v in edges: outgoing[u] += 1; incoming[v] += 1
    return incoming, outgoing


def randomize(nodes: set[int], edges: set[tuple[int, int]], attempts: int, seed: int) -> set[tuple[int, int]]:
    result = set(edges)
    edge_list = list(result)
    rng = random.Random(seed)
    for _ in range(attempts):
        if len(edge_list) < 2: break
        x, y = rng.sample(range(len(edge_list)), 2)
        a, b = edge_list[x]; c, d = edge_list[y]
        e1, e2 = (a, d), (c, b)
        if a == d or c == b or e1 in result or e2 in result or e1 == e2: continue
        result.remove((a, b)); result.remove((c, d))
        result.add(e1); result.add(e2)
        edge_list[x], edge_list[y] = e1, e2
    assert degrees(nodes, result) == degrees(nodes, edges), "Degree sequence changed during swaps"
    return result


def z_scores(observed: list[int], samples: list[list[int]]) -> list[float]:
    result = []
    for k, value in enumerate(observed):
        vals = [row[k] for row in samples]
        mean = sum(vals) / len(vals)
        sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / len(vals))
        result.append((value - mean) / sd if sd else 0.0)
    return result


def save_grouped_chart(result: dict, path: Path) -> None:
    """Write the required grouped Z-score chart as a dependency-free SVG."""
    p, A, B = result["parameters"], result["A"], result["B"]
    width, height = 1000, 560
    left, right, top, bottom = 72, 30, 66, 82
    all_values = A["z_scores"] + B["z_scores"] + [-2, 2]
    low = min(-3.0, math.floor(min(all_values) - 0.5))
    high = max(3.0, math.ceil(max(all_values) + 0.5))
    plot_h, plot_w = height - top - bottom, width - left - right
    y = lambda value: top + (high - value) * plot_h / (high - low)
    zero = y(0)
    colors = ("#2563eb", "#f97316")
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             f'<text x="{width/2}" y="30" text-anchor="middle" font-family="Arial" font-size="19" font-weight="bold">Email network triad motifs — R={p["R"]}</text>']
    for tick in range(math.floor(low), math.ceil(high) + 1):
        yy = y(tick)
        dash = ' stroke-dasharray="7,5"' if tick in (-2, 2) else ""
        color = "#b91c1c" if tick in (-2, 2) else "#dddddd"
        parts.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{width-right}" y2="{yy:.1f}" stroke="{color}"{dash}/>')
        parts.append(f'<text x="{left-10}" y="{yy+4:.1f}" text-anchor="end" font-family="Arial" font-size="11">{tick}</text>')
    band = plot_w / 13
    bar_w = min(14, band * .28)
    for idx, cls in enumerate(range(1, 14)):
        center = left + band * (idx + .5)
        for series, data in enumerate((A, B)):
            value = data["z_scores"][idx]
            xx = center + (-bar_w/2 if series == 0 else bar_w/2)
            yy = y(max(0, value)) if value >= 0 else zero
            hh = abs(y(value) - zero)
            parts.append(f'<rect x="{xx-bar_w/2:.1f}" y="{yy:.1f}" width="{bar_w:.1f}" height="{hh:.1f}" fill="{colors[series]}"/>')
        parts.append(f'<text x="{center:.1f}" y="{height-bottom+23}" text-anchor="middle" font-family="Arial" font-size="12">{cls}</text>')
    parts += [f'<text x="{width/2}" y="{height-15}" text-anchor="middle" font-family="Arial" font-size="14">Triad class</text>',
              f'<text transform="translate(18 {height/2}) rotate(-90)" text-anchor="middle" font-family="Arial" font-size="14">Z-score</text>',
              f'<rect x="{width-280}" y="{height-46}" width="12" height="12" fill="{colors[0]}"/><text x="{width-263}" y="{height-36}" font-family="Arial" font-size="12">Department {A["department"]}</text>',
              f'<rect x="{width-145}" y="{height-46}" width="12" height="12" fill="{colors[1]}"/><text x="{width-128}" y="{height-36}" font-family="Arial" font-size="12">Department {B["department"]}</text>',
              '</svg>']
    path.write_text("\n".join(parts), encoding="utf-8")


def analyze(dept: int, labels: dict[int, int], edges: set[tuple[int, int]], p: dict, offset: int):
    nodes, subedges = induced_graph(dept, labels, edges)
    observed = triad_census(nodes, subedges)
    attempts = p["swap_multiplier"] * len(subedges)
    samples = [triad_census(nodes, randomize(nodes, subedges, attempts, p["seed"] + offset + k))
               for k in range(p["random_networks"])]
    z = z_scores(observed, samples)
    return {"department": dept, "nodes": len(nodes), "edges": len(subedges), "counts": observed,
            "z_scores": z, "motifs": [k + 1 for k, v in enumerate(z) if v > 2],
            "anti_motifs": [k + 1 for k, v in enumerate(z) if v < -2]}


def main():
    ap = argparse.ArgumentParser(description="Find significant directed triad motifs in two SNAP email departments")
    ap.add_argument("--r", type=int, required=True, help="sum of the last four digits of each member's roll number")
    args = ap.parse_args()
    edges, labels = load_data()
    p = derive_parameters(args.r, edges, labels)
    print("Parameters:", json.dumps(p, indent=2))
    A = analyze(p["department_A"], labels, edges, p, 0)
    B = analyze(p["department_B"], labels, edges, p, p["random_networks"])
    result = {"parameters": p, "A": A, "B": B}
    (ROOT / "results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("Class | A count | B count | A Z | B Z")
    for k in range(13): print(f"{k+1:5} | {A['counts'][k]:7} | {B['counts'][k]:7} | {A['z_scores'][k]:.3f} | {B['z_scores'][k]:.3f}")
    print("Motifs A/B:", A["motifs"], B["motifs"])
    print("Anti-motifs A/B:", A["anti_motifs"], B["anti_motifs"])
    save_grouped_chart(result, ROOT / "motif_zscores.svg")
    print("Chart saved to motif_zscores.svg")
    print("Interpretation: compare motif/anti-motif classes and their Z-scores for the two departments; edit README with the observed pattern after running.")


if __name__ == "__main__": main()
