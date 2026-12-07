"""Fault operators: one injected misconfiguration per variant."""

from __future__ import annotations

import copy

import model
import rubric

from . import Expectation


def connected_topics(desc: dict) -> list[str]:
    pubs, subs = model.endpoints(desc)
    return sorted(t for t in pubs if subs.get(t))


def _topic_fault(desc, rng, name, rule, mutate):
    d = copy.deepcopy(desc)
    topics = connected_topics(d)
    if not topics:
        return None
    tid = rng.choice(topics)
    mutate(d, tid, rng)
    sev = rubric.topic_severity(d, rule, tid)
    return d, Expectation(name, "fault", rule, tid, [], sev, rubric.blocks(sev), True)


def _pub_sub(d, tid):
    pubs, subs = model.endpoints(d)
    return [ep for _, ep in pubs[tid]], [ep for _, ep in subs[tid]]


def durability_downgrade(desc, rng):
    """Publisher offers VOLATILE while a subscriber requests TRANSIENT_LOCAL."""
    def m(d, tid, rng):
        pubs, subs = _pub_sub(d, tid)
        sub = rng.choice(subs)
        if model.rank(model.DURABILITY, sub["durability"]) < 1:
            sub["durability"] = "TRANSIENT_LOCAL"
        for p in pubs:
            if model.partitions(p) & model.partitions(sub):
                p["durability"] = "VOLATILE"
    return _topic_fault(desc, rng, "durability_downgrade", "RXO_MISMATCH", m)


def reliability_downgrade(desc, rng):
    """Publisher offers BEST_EFFORT while a subscriber requests RELIABLE."""
    def m(d, tid, rng):
        pubs, subs = _pub_sub(d, tid)
        sub = rng.choice(subs)
        sub["reliability"] = "RELIABLE"
        for p in pubs:
            if model.partitions(p) & model.partitions(sub):
                p["reliability"] = "BEST_EFFORT"
    return _topic_fault(desc, rng, "reliability_downgrade", "RXO_MISMATCH", m)


def partition_split(desc, rng):
    """A subscriber is configured into a PARTITION no publisher writes to."""
    def m(d, tid, rng):
        _, subs = _pub_sub(d, tid)
        rng.choice(subs)["partition"] = ["INJECTED_PARTITION"]
    return _topic_fault(desc, rng, "partition_split", "PARTITION_MISMATCH", m)


def orphan_no_subscribers(desc, rng):
    """A refactoring removes every subscriber of a topic."""
    def m(d, tid, rng):
        for a in d["apps"]:
            a["subscribes"] = [ep for ep in a["subscribes"] if ep["topic"] != tid]
    return _topic_fault(desc, rng, "orphan_no_subscribers", "ORPHAN_TOPIC", m)


def orphan_no_publishers(desc, rng):
    """A refactoring removes every publisher of a topic."""
    def m(d, tid, rng):
        for a in d["apps"]:
            a["publishes"] = [ep for ep in a["publishes"] if ep["topic"] != tid]
    return _topic_fault(desc, rng, "orphan_no_publishers", "ORPHAN_TOPIC", m)


def schema_name_mismatch(desc, rng):
    """One endpoint binds a different message type name to the topic."""
    def m(d, tid, rng):
        pubs, subs = _pub_sub(d, tid)
        ep = rng.choice(pubs + subs)
        ep["schema"] = model.index(d)["topics"][tid]["schema"] + "_v2"
    return _topic_fault(desc, rng, "schema_name_mismatch", "SCHEMA_MISMATCH", m)


def core_overalloc(desc, rng):
    """Hosted applications request one core more than the host has."""
    d = copy.deepcopy(desc)
    hosted = sorted({a["node"] for a in d["apps"]})
    if not hosted:
        return None
    nid = rng.choice(hosted)
    node = model.index(d)["nodes"][nid]
    app = rng.choice([a for a in d["apps"] if a["node"] == nid])
    extra = node["cpu_cores"] - model.node_load(d)[nid] + 1
    app["cores"] += extra
    app["core_mask"] = app["core_mask"] + list(range(node["cpu_cores"], node["cpu_cores"] + extra))
    sev = rubric.node_severity(d, "CPU_OVERALLOC", nid)
    return d, Expectation("core_overalloc", "fault", "CPU_OVERALLOC", nid, [], sev,
                          rubric.blocks(sev), True)


def _subscribe_compatible(d, app, tid, rng):
    pubs, _ = _pub_sub(d, tid)
    pub = rng.choice(pubs)
    topic = model.index(d)["topics"][tid]
    app["subscribes"].append({"topic": tid, "reliability": "BEST_EFFORT", "durability": "VOLATILE",
                              "partition": list(pub.get("partition") or model.DEFAULT_PARTITION),
                              "schema": topic.get("schema"), "fields": list(topic.get("fields", []))})


def dependency_cycle(desc, rng):
    """An upstream application starts consuming a downstream topic (feedback loop)."""
    d = copy.deepcopy(desc)
    deps = model.depends_on(d)
    pubs, _ = model.endpoints(d)
    apps = model.index(d)["apps"]
    candidates = [(p, t) for t, ps in pubs.items() for p, _ in ps]
    rng.shuffle(candidates)
    for pid, tid in candidates:
        reach = model.reachable(deps, pid)
        upstream = sorted(x for x in reach if x != pid
                          and tid not in {ep["topic"] for ep in apps[x]["subscribes"]})
        if upstream:
            xid = rng.choice(upstream)
            _subscribe_compatible(d, apps[xid], tid, rng)
            comp = next(c for c in model.tarjan_scc(model.depends_on(d)) if xid in c)
            sev = rubric.apps_severity(d, "CYCLE", comp)
            return d, Expectation("dependency_cycle", "fault", "CYCLE", xid, comp, sev,
                                  rubric.blocks(sev), True)
    return None


# --- specified-only capabilities: expected to be missed by the implemented catalog ---

def core_mask_overlap(desc, rng):
    """Two co-hosted applications are pinned to overlapping cores within capacity."""
    d = copy.deepcopy(desc)
    by_node: dict[str, list] = {}
    for a in d["apps"]:
        by_node.setdefault(a["node"], []).append(a)
    shared = sorted(n for n, apps in by_node.items() if len(apps) >= 2)
    if not shared:
        return None
    nid = rng.choice(shared)
    a, b = rng.sample(by_node[nid], 2)
    b["core_mask"] = (a["core_mask"] * b["cores"])[: b["cores"]]
    sev = rubric.node_severity(d, "CORE_MASK_OVERLAP", nid)
    return d, Expectation("core_mask_overlap", "miss", "CORE_MASK_OVERLAP", nid, [], sev,
                          rubric.blocks(sev), False)


def field_schema_mismatch(desc, rng):
    """Same message type name, but a subscriber expects a renamed field."""
    def m(d, tid, rng):
        _, subs = _pub_sub(d, tid)
        sub = rng.choice(subs)
        fields = list(sub.get("fields") or ["id"])
        fields[0] = fields[0] + "_renamed"
        sub["fields"] = fields
    out = _topic_fault(desc, rng, "field_schema_mismatch", "SCHEMA_FIELD_MISMATCH", m)
    if out:
        out[1].kind, out[1].detectable = "miss", False
    return out


OPERATORS = {f.__name__: f for f in [
    durability_downgrade, reliability_downgrade, partition_split,
    orphan_no_subscribers, orphan_no_publishers, schema_name_mismatch,
    core_overalloc, dependency_cycle, core_mask_overlap, field_schema_mismatch,
]}

