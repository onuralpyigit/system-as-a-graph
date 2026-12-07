"""Adapters between a prototype's native descriptor format and the canonical schema.

The harness mutates canonical descriptors (schema.md) and hands the gate a file
in the gate's *native* format. To run the harness against another gate, write
one subclass of Adapter and pass it with ``--adapter mymodule:MyAdapter``:

  load(path)              native file -> (canonical dict, opaque native context)
  save(canonical, ctx, path)  write the mutated canonical dict back in native
                          form, keeping native fields the canonical model does
                          not carry (use ``ctx`` for that)
  parse_report(proc)      gate process result -> list of violations, each
                          {"rule", "entity", "severity", optional "members"},
                          with rule names mapped onto the canonical names
                          (RXO_MISMATCH, PARTITION_MISMATCH, ORPHAN_TOPIC,
                          SCHEMA_MISMATCH, CPU_OVERALLOC, CYCLE, ...)
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path


class Adapter:
    rule_map: dict[str, str] = {}

    def load(self, path: Path) -> tuple[dict, object]:
        raise NotImplementedError

    def save(self, canonical: dict, ctx: object, path: Path) -> None:
        raise NotImplementedError

    def parse_report(self, proc: subprocess.CompletedProcess) -> list[dict]:
        """Default: JSON on stdout with a top-level "violations" list."""
        if proc.returncode == 2 or not proc.stdout.strip():
            return []
        viols = json.loads(proc.stdout).get("violations", [])
        for v in viols:
            v["rule"] = self.rule_map.get(v["rule"], v["rule"])
        return viols


class CanonicalJson(Adapter):
    """Identity adapter: the gate reads the canonical JSON schema directly (toy gate)."""

    def load(self, path: Path) -> tuple[dict, object]:
        return json.loads(Path(path).read_text()), None

    def save(self, canonical: dict, ctx: object, path: Path) -> None:
        Path(path).write_text(json.dumps(canonical))


def resolve(spec: str) -> Adapter:
    """'module:Class' -> instance; module is imported from the working directory."""
    import importlib

    mod, _, cls = spec.partition(":")
    return getattr(importlib.import_module(mod), cls)()
