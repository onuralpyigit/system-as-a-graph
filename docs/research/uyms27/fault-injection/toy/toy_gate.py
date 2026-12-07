#!/usr/bin/env python3
"""Reference (toy) SaaG gate over the canonical descriptor schema.

It implements the rules the paper lists as implemented, at the same
granularity: RxO matching on reliability/durability per publisher-subscriber
pair, PARTITION matching, per-host core capacity, topic continuity, schema
match by *name* only, and dependency cycles (Tarjan SCC). Core-mask overlap
and field-level schema checks are deliberately absent (specified only).

Output: JSON on stdout {"violations": [{"rule", "entity", "severity", ...}],
"blocking": bool}. Exit 0 = pass, 1 = S1/S2 present (blocked), 2 = error.

Options:
  --baseline FILE   delta-aware gating: ignore violations whose (rule, entity)
                    also occur on the baseline descriptor
  --waivers FILE    JSON list of {"rule", "entity", "expires": "YYYY-MM-DD"}
  --severity-blind  block on any violation (ablation of the rubric)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import model  # noqa: E402
import rubric  # noqa: E402


def audit(desc: dict) -> list[dict]:
    out: list[dict] = []
    topics = model.index(desc)["topics"]
    pubs, subs = model.endpoints(desc)

    for tid in sorted(topics):
        p, s = pubs.get(tid, []), subs.get(tid, [])
        if not p or not s:
            out.append(_v(desc, "ORPHAN_TOPIC", tid,
                          detail="no subscribers" if p else "no publishers"))
            continue
        schema = topics[tid].get("schema")
        if any(ep.get("schema", schema) != schema for _, ep in p + s):
            out.append(_v(desc, "SCHEMA_MISMATCH", tid))
        rxo = part = False
        for _, sep in s:
            same = [pep for _, pep in p if model.partitions(pep) & model.partitions(sep)]
            if not same:
                part = True
            elif not all(model.offered_satisfies(pep, sep) for pep in same):
                rxo = True
        if part:
            out.append(_v(desc, "PARTITION_MISMATCH", tid))
        if rxo:
            out.append(_v(desc, "RXO_MISMATCH", tid))

    load = model.node_load(desc)
    for n in desc["nodes"]:
        if load.get(n["id"], 0) > n["cpu_cores"]:
            out.append({"rule": "CPU_OVERALLOC", "entity": n["id"],
                        "severity": rubric.node_severity(desc, "CPU_OVERALLOC", n["id"]),
                        "detail": f"{load[n['id']]} > {n['cpu_cores']} cores"})

    for comp in model.tarjan_scc(model.depends_on(desc)):
        out.append({"rule": "CYCLE", "entity": comp[0], "members": comp,
                    "severity": rubric.apps_severity(desc, "CYCLE", comp)})
    return out


def _v(desc: dict, rule: str, topic: str, **extra) -> dict:
    return {"rule": rule, "entity": topic,
            "severity": rubric.topic_severity(desc, rule, topic), **extra}


def key(v: dict) -> tuple[str, str]:
    return v["rule"], v["entity"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("descriptor")
    ap.add_argument("--baseline")
    ap.add_argument("--waivers")
    ap.add_argument("--severity-blind", action="store_true")
    a = ap.parse_args(argv)
    try:
        viols = audit(json.loads(Path(a.descriptor).read_text()))
        if a.baseline:
            known = {key(v) for v in audit(json.loads(Path(a.baseline).read_text()))}
            viols = [v for v in viols if key(v) not in known]
        if a.waivers:
            today = dt.date.today().isoformat()
            live = {(w["rule"], w["entity"]) for w in json.loads(Path(a.waivers).read_text())
                    if w.get("expires", "9999-12-31") >= today}
            viols = [v for v in viols if key(v) not in live]
    except Exception as exc:  # parse or model error -> exit 2 (fail-closed upstream)
        print(json.dumps({"error": str(exc)}))
        return 2
    blocking = bool(viols) if a.severity_blind else any(rubric.blocks(v["severity"]) for v in viols)
    print(json.dumps({"violations": viols, "blocking": blocking}, indent=1))
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())
