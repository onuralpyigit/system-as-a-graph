#!/usr/bin/env python3
"""Generate clean, layered toy descriptors in the canonical schema.

A clean descriptor satisfies every rule of toy_gate.py: each topic has at
least one publisher and one subscriber, offered QoS dominates requested QoS,
endpoints of a topic share its partition and schema, hosts have spare core
capacity, core masks are disjoint, and data flows strictly forward through
layers (so DEPENDS_ON is acyclic).

These profiles are generic size classes, NOT the naval platform profiles of
the internal prototype; real runs use the internal generator.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import model  # noqa: E402

PROFILES = {
    # name: (layers, apps per layer, nodes)
    "small": (4, 10, 4),
    "medium": (5, 30, 12),
    "large": (6, 60, 30),
}
FIELDS = ["id", "time", "pos", "vel", "cov", "class", "status", "src"]


def generate(profile: str, seed: int) -> dict:
    layers, per_layer, n_nodes = PROFILES[profile]
    rng = random.Random(f"{profile}:{seed}")
    apps, topics, layer_topics = [], [], []

    for li in range(layers):
        ids = [f"app_{li}_{k}" for k in range(per_layer)]
        produced = []
        for aid in ids:
            app = {"id": aid, "node": None, "cores": rng.choice([1, 1, 2]),
                   "core_mask": [], "publishes": [], "subscribes": [], "uses": []}
            if li < layers - 1:  # sinks in the last layer publish nothing
                for k in range(rng.choice([1, 1, 2])):
                    tid = f"t_{aid}_{k}"
                    rel = rng.choice(model.RELIABILITY)
                    dur = rng.choice(model.DURABILITY[:3])
                    part = rng.choice([[""], [""], ["A"], ["B"]])
                    fields = rng.sample(FIELDS, rng.randint(3, 6))
                    topics.append({"id": tid,
                                   "criticality": rng.choices(model.CRITICALITY, [4, 4, 2])[0],
                                   "schema": f"Msg_{tid}", "fields": fields})
                    app["publishes"].append({"topic": tid, "reliability": rel, "durability": dur,
                                             "partition": part, "schema": f"Msg_{tid}",
                                             "fields": list(fields)})
                    produced.append((tid, rel, dur, part, fields))
            apps.append(app)
        layer_topics.append(produced)

        if li > 0:  # wire every topic of the previous layer to >=1 subscriber here
            prev = layer_topics[li - 1]
            for j, (tid, rel, dur, part, fields) in enumerate(prev):
                subscribers = {ids[j % per_layer]} | set(rng.sample(ids, rng.randint(0, 2)))
                for sid in sorted(subscribers):
                    sub = next(a for a in apps if a["id"] == sid)
                    sub["subscribes"].append({
                        "topic": tid,
                        "reliability": model.RELIABILITY[rng.randint(0, model.RELIABILITY.index(rel))],
                        "durability": model.DURABILITY[rng.randint(0, model.DURABILITY.index(dur))],
                        "partition": list(part), "schema": f"Msg_{tid}", "fields": list(fields)})

    nodes = [{"id": f"node_{k}", "cpu_cores": 0} for k in range(n_nodes)]
    for i, app in enumerate(apps):
        node = nodes[i % n_nodes] if i < n_nodes else rng.choice(nodes)
        app["node"] = node["id"]
        app["core_mask"] = list(range(node["cpu_cores"], node["cpu_cores"] + app["cores"]))
        node["cpu_cores"] += app["cores"]
    for node in nodes:  # spare capacity, so moves and benign edits fit
        node["cpu_cores"] += rng.randint(2, 4)

    libs = [{"id": f"lib_{k}"} for k in range(max(3, len(apps) // 10))]
    for app in apps:
        app["uses"] = sorted({lib["id"] for lib in rng.sample(libs, rng.randint(1, 3))})
    brokers = [{"id": f"broker_{k}", "node": nodes[k % n_nodes]["id"],
                "routes": sorted(t["id"] for t in topics[k::max(1, n_nodes // 4)])}
               for k in range(max(1, n_nodes // 4))]
    return {"profile": profile, "seed": seed, "nodes": nodes, "brokers": brokers,
            "topics": topics, "apps": apps, "libraries": libs}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--profiles", nargs="+", default=list(PROFILES))
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--out", default="out/configs")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for p in a.profiles:
        for s in range(a.seeds):
            (out / f"{p}_s{s}.json").write_text(json.dumps(generate(p, s), indent=1))
    print(f"wrote {len(a.profiles) * a.seeds} descriptors to {out}")


if __name__ == "__main__":
    main()
