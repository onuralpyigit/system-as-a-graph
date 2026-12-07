"""Benign near-miss operators: valid edits close to a fault. Must not be flagged."""

from __future__ import annotations

import copy

import model

from . import Expectation
from .faults import _pub_sub, _subscribe_compatible, connected_topics


def _ok(d, name):
    return d, Expectation(name, "benign")


def qos_upgrade_offered(desc, rng):
    """Publisher offers stronger reliability/durability than before (still compatible)."""
    d = copy.deepcopy(desc)
    topics = connected_topics(d)
    if not topics:
        return None
    pubs, _ = _pub_sub(d, rng.choice(topics))
    p = rng.choice(pubs)
    p["reliability"] = "RELIABLE"
    p["durability"] = model.DURABILITY[min(len(model.DURABILITY) - 1,
                                           model.rank(model.DURABILITY, p["durability"]) + 1)]
    return _ok(d, "qos_upgrade_offered")


def cores_at_capacity(desc, rng):
    """Host load raised to exactly its core count (allowed)."""
    d = copy.deepcopy(desc)
    load = model.node_load(d)
    nodes = [n for n in d["nodes"] if load.get(n["id"], 0) and n["cpu_cores"] > load[n["id"]]]
    if not nodes:
        return None
    n = rng.choice(nodes)
    app = rng.choice([a for a in d["apps"] if a["node"] == n["id"]])
    extra = n["cpu_cores"] - load[n["id"]]
    used = {c for a in d["apps"] if a["node"] == n["id"] for c in a["core_mask"]}
    app["cores"] += extra
    app["core_mask"] += [c for c in range(n["cpu_cores"]) if c not in used][:extra]
    return _ok(d, "cores_at_capacity")


def move_app_node(desc, rng):
    """Application redeployed to another host with spare cores (subscriptions unchanged)."""
    d = copy.deepcopy(desc)
    load = model.node_load(d)
    app = rng.choice(d["apps"])
    targets = [n for n in d["nodes"] if n["id"] != app["node"]
               and n["cpu_cores"] - load.get(n["id"], 0) >= app["cores"]]
    if not targets:
        return None
    n = rng.choice(targets)
    used = {c for a in d["apps"] if a["node"] == n["id"] for c in a["core_mask"]}
    app["node"] = n["id"]
    app["core_mask"] = [c for c in range(n["cpu_cores"]) if c not in used][: app["cores"]]
    return _ok(d, "move_app_node")


def acyclic_subscription(desc, rng):
    """A new compatible subscription that does not close a dependency cycle."""
    d = copy.deepcopy(desc)
    deps = model.depends_on(d)
    pubs, _ = model.endpoints(d)
    apps = model.index(d)["apps"]
    candidates = [(p, t) for t, ps in pubs.items() for p, _ in ps]
    rng.shuffle(candidates)
    for pid, tid in candidates[:50]:
        reach = model.reachable(deps, pid)
        options = sorted(x for x in deps if x not in reach
                         and tid not in {ep["topic"] for ep in apps[x]["subscribes"]})
        if options:
            _subscribe_compatible(d, apps[rng.choice(options)], tid, rng)
            return _ok(d, "acyclic_subscription")
    return None


OPERATORS = {f.__name__: f for f in [
    qos_upgrade_offered, cores_at_capacity, move_app_node, acyclic_subscription,
]}
