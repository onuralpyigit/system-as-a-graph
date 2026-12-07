"""S1-S4 severity rubric (adapted from MIL-STD-882E), as stated in the paper.

Operators use it to state the *expected* severity of an injected fault. The toy
gate uses it too, so on the toy gate severity agreement is by construction; on
the real prototype it is an independent check of the prototype's grading.
"""

from __future__ import annotations

import model

BLOCKING = {"S1", "S2"}

_BY_CRITICALITY = {
    # rule: (safety, mission, auxiliary)
    "RXO_MISMATCH": ("S1", "S2", "S3"),
    "PARTITION_MISMATCH": ("S1", "S2", "S3"),
    "ORPHAN_TOPIC": ("S2", "S2", "S3"),
    "SCHEMA_MISMATCH": ("S2", "S2", "S3"),
    "SCHEMA_FIELD_MISMATCH": ("S2", "S2", "S3"),
    "CPU_OVERALLOC": ("S1", "S2", "S3"),
    "CORE_MASK_OVERLAP": ("S1", "S2", "S3"),
    "CYCLE": ("S2", "S2", "S3"),
}


def severity(rule: str, criticality: str) -> str:
    safety, mission, aux = _BY_CRITICALITY[rule]
    return {"safety": safety, "mission": mission, "auxiliary": aux}[criticality]


def topic_severity(desc: dict, rule: str, topic: str) -> str:
    return severity(rule, model.index(desc)["topics"][topic]["criticality"])


def node_severity(desc: dict, rule: str, node: str) -> str:
    crit = model.app_criticality(desc)
    hosted = [crit[a["id"]] for a in desc["apps"] if a["node"] == node]
    return severity(rule, max(hosted, key=model.CRITICALITY.index) if hosted else "auxiliary")


def apps_severity(desc: dict, rule: str, apps: list[str]) -> str:
    crit = model.app_criticality(desc)
    return severity(rule, max((crit[a] for a in apps), key=model.CRITICALITY.index))


def blocks(sev: str) -> bool:
    return sev in BLOCKING
