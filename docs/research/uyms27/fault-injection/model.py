"""Canonical descriptor model shared by operators, the toy gate and the harness.

The canonical schema is documented in schema.md. A real prototype's descriptor
format is converted to and from it by an adapter (adapter.py).
"""

from __future__ import annotations

from collections import defaultdict

RELIABILITY = ["BEST_EFFORT", "RELIABLE"]
DURABILITY = ["VOLATILE", "TRANSIENT_LOCAL", "TRANSIENT", "PERSISTENT"]
CRITICALITY = ["auxiliary", "mission", "safety"]
DEFAULT_PARTITION = [""]


def rank(order: list[str], value: str) -> int:
    return order.index(value)


def partitions(ep: dict) -> set[str]:
    return set(ep.get("partition") or DEFAULT_PARTITION)


def offered_satisfies(pub: dict, sub: dict) -> bool:
    """DDS Request/Offered rule: offered must be at least as strong as requested."""
    return (rank(RELIABILITY, pub["reliability"]) >= rank(RELIABILITY, sub["reliability"])
            and rank(DURABILITY, pub["durability"]) >= rank(DURABILITY, sub["durability"]))


def index(desc: dict) -> dict:
    return {
        "apps": {a["id"]: a for a in desc["apps"]},
        "topics": {t["id"]: t for t in desc["topics"]},
        "nodes": {n["id"]: n for n in desc["nodes"]},
    }


def endpoints(desc: dict) -> tuple[dict, dict]:
    """topic id -> list of (app id, endpoint) for publishers and subscribers."""
    pubs, subs = defaultdict(list), defaultdict(list)
    for a in desc["apps"]:
        for ep in a.get("publishes", []):
            pubs[ep["topic"]].append((a["id"], ep))
        for ep in a.get("subscribes", []):
            subs[ep["topic"]].append((a["id"], ep))
    return pubs, subs


def depends_on(desc: dict) -> dict[str, set[str]]:
    """DEPENDS_ON projection (app_to_app): subscriber depends on publisher."""
    pubs, subs = endpoints(desc)
    g: dict[str, set[str]] = {a["id"]: set() for a in desc["apps"]}
    for t, ss in subs.items():
        for s, _ in ss:
            for p, _ in pubs.get(t, []):
                if p != s:
                    g[s].add(p)
    return g


def reachable(g: dict[str, set[str]], src: str) -> set[str]:
    """Every vertex reachable from src (including src)."""
    seen, stack = {src}, [src]
    while stack:
        for w in g.get(stack.pop(), ()):
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return seen


def reaches(g: dict[str, set[str]], src: str, dst: str) -> bool:
    return dst in reachable(g, src)


def tarjan_scc(g: dict[str, set[str]]) -> list[list[str]]:
    """Iterative Tarjan; returns SCCs with more than one member, members sorted."""
    idx, low, on, stack, out, counter = {}, {}, set(), [], [], [0]
    for root in sorted(g):
        if root in idx:
            continue
        work = [(root, iter(sorted(g[root])))]
        idx[root] = low[root] = counter[0]
        counter[0] += 1
        stack.append(root)
        on.add(root)
        while work:
            v, it = work[-1]
            advanced = False
            for w in it:
                if w not in idx:
                    idx[w] = low[w] = counter[0]
                    counter[0] += 1
                    stack.append(w)
                    on.add(w)
                    work.append((w, iter(sorted(g.get(w, ())))))
                    advanced = True
                    break
                if w in on:
                    low[v] = min(low[v], idx[w])
            if advanced:
                continue
            work.pop()
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[v])
            if low[v] == idx[v]:
                comp = []
                while True:
                    w = stack.pop()
                    on.discard(w)
                    comp.append(w)
                    if w == v:
                        break
                if len(comp) > 1:
                    out.append(sorted(comp))
    return out


def app_criticality(desc: dict) -> dict[str, str]:
    """Highest criticality among the topics an app publishes or subscribes to."""
    topics = index(desc)["topics"]
    out = {}
    for a in desc["apps"]:
        levels = [topics[ep["topic"]]["criticality"]
                  for ep in a.get("publishes", []) + a.get("subscribes", [])
                  if ep["topic"] in topics]
        out[a["id"]] = max(levels, key=CRITICALITY.index) if levels else "auxiliary"
    return out


def node_load(desc: dict) -> dict[str, int]:
    load = defaultdict(int)
    for a in desc["apps"]:
        load[a["node"]] += a.get("cores", 0)
    return load
