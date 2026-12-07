"""Mutation operators over canonical descriptors.

Each operator is a pure function ``op(desc, rng) -> (mutated, Expectation) | None``.
It deep-copies ``desc``, injects exactly one change and states what a gate
implementing the paper's rule catalog *should* report. ``None`` means the
descriptor has no eligible target.

Kinds:
  fault   a misconfiguration an implemented rule targets (counts toward recall)
  miss    a misconfiguration only a *specified* rule would catch (measures the
          intended-vs-implemented gap; expected to be missed)
  benign  a near-miss edit that is still valid (must NOT be flagged)
"""

from __future__ import annotations

import random
from dataclasses import asdict, dataclass, field


@dataclass
class Expectation:
    operator: str
    kind: str                      # fault | miss | benign
    rule: str | None = None
    entity: str | None = None
    members: list[str] = field(default_factory=list)
    severity: str | None = None
    block: bool = False            # ideal gate decision under the rubric
    detectable: bool = False       # by the rules the paper lists as implemented

    def as_dict(self) -> dict:
        return asdict(self)


from . import benign, faults  # noqa: E402

REGISTRY = {**faults.OPERATORS, **benign.OPERATORS}


def apply(name: str, desc: dict, seed: int):
    """Apply operator `name` deterministically for `seed`."""
    return REGISTRY[name](desc, random.Random(seed))
