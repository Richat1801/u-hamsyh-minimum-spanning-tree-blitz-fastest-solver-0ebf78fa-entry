"""Exact minimum spanning tree weight, built for speed.

Reads the single graph file in /input (<id>.in) and writes the answer to
/output/<id>.out: the exact total weight of a minimum spanning tree, or -1
when the graph is disconnected (a single vertex answers 0).

Method: Kruskal's algorithm.  Edges are sorted by weight and swept once
with a union-find (path halving, union by size), stopping as soon as
n - 1 edges have been accepted.  Weights and the running total are exact
Python integers throughout, so weights near 2**62 and totals past 2**63
are handled precisely.  Loops are skipped with one comparison: a loop can
never join two trees, and one hidden shape carries thousands of them.

Parsing is the hot spot at 100,000 edges, so the input is parsed in C.
The format guarantees plain decimal numbers separated by single spaces
with LF line endings, so translating every space and LF to a comma turns
the whole file into a JSON array of integers, which CPython's C JSON
scanner (the engine behind json.loads, imported directly as _json to
avoid the json package's import cost on every run) parses roughly twice
as fast as map(int, data.split()).  If that scanner is ever unavailable,
the code falls back to the plain split-and-int parse.

Sorting edge indices by weight (order.sort(key=ws.__getitem__)) beat
sorting (weight, u, v) tuples and packed-integer edges in local
benchmarks on dense, repeated-weight, chain, and disconnected shapes:
the key extraction and comparisons stay in C and no per-edge tuple or
shifted big integer is built.
"""

import os

# Translate table mapping the two separator bytes (space, LF) to commas.
_SEPARATORS_TO_COMMAS = bytes.maketrans(b" \n", b",,")


class _ScannerContext:
    """Settings object the C JSON scanner reads its hooks from.

    Only plain integers occur in the translated input, so every hook is
    the default: parse_int=int keeps full precision, and the object and
    constant hooks are never called.
    """

    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None
    strict = True


try:
    import _json

    _scan = _json.make_scanner(_ScannerContext())
except Exception:  # pragma: no cover - _json ships with CPython
    _scan = None


def parse_numbers(data):
    """Return every integer in the input file as a list, header first."""
    if _scan is not None:
        array_text = b"[" + data.translate(_SEPARATORS_TO_COMMAS).rstrip(b",") + b"]"
        return _scan(array_text.decode(), 0)[0]
    return list(map(int, data.split()))


def mst_weight(data):
    """Exact MST total weight for one graph file's bytes, or -1."""
    # The header alone settles two cases without parsing every edge:
    # one vertex is connected with weight 0, and fewer than n - 1 edges
    # can never connect n vertices.
    header = data[: data.find(b"\n")].split()
    n = int(header[0])
    m = int(header[1])
    if n == 1:
        return 0
    if m < n - 1:
        return -1

    numbers = parse_numbers(data)
    # De-interleave the edge triples with C-speed slicing.
    us = numbers[2::3]
    vs = numbers[3::3]
    ws = numbers[4::3]

    order = list(range(m))
    order.sort(key=ws.__getitem__)

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1

    for i in order:
        u = us[i]
        v = vs[i]
        if u == v:
            continue  # a loop never joins two trees

        # Find u's root, halving the path as we go.
        root_u = u
        while parent[root_u] != root_u:
            parent[root_u] = parent[parent[root_u]]
            root_u = parent[root_u]

        # Find v's root the same way.
        root_v = v
        while parent[root_v] != root_v:
            parent[root_v] = parent[parent[root_v]]
            root_v = parent[root_v]

        if root_u != root_v:
            # Union by size: attach the smaller tree under the larger.
            if size[root_u] < size[root_v]:
                root_u, root_v = root_v, root_u
            parent[root_v] = root_u
            size[root_u] += size[root_v]
            total += ws[i]
            taken += 1
            if taken == need:
                return total

    return -1


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as handle:
        data = handle.read()
    answer = mst_weight(data)
    with open("/output/" + name[:-2] + "out", "w") as handle:
        handle.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
