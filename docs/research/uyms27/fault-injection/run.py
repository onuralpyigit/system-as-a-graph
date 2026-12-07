#!/usr/bin/env python3
"""Black-box fault-injection runner for a SaaG-style CI gate.

For every clean descriptor in --configs it runs the gate once on the clean
descriptor (false-positive baseline), then once per (operator, variant), and
optionally the delta-aware gating scenario (RQ3). One CSV row per gate run.

The CSV holds no entity names or configuration content: only operator, rule
and severity labels, match flags, exit codes and timings, so it can leave a
restricted environment.

Example (toy gate):
  python toy/generate.py --seeds 3
  python run.py --configs out/configs \
      --gate-cmd "python toy/toy_gate.py {descriptor}" \
      --delta-cmd "python toy/toy_gate.py {descriptor} --baseline {baseline}"
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import shlex
import subprocess
import sys
import tempfile
import time
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import adapter as adapters  # noqa: E402
import operators  # noqa: E402
from operators import Expectation  # noqa: E402

FIELDS = ["config", "profile", "kind", "operator", "variant", "exp_rule", "exp_severity",
          "exp_block", "detectable", "exit_code", "n_viol", "matched", "sev_ok", "n_extra",
          "extra_rules", "rules", "severities", "blind_block", "wall_s"]


def seed_of(*parts) -> int:
    return zlib.crc32("|".join(map(str, parts)).encode())


def matches(v: dict, exp: Expectation) -> bool:
    if v["rule"] != exp.rule:
        return False
    members = set(v.get("members") or [])
    return v["entity"] == exp.entity or exp.entity in members or v["entity"] in set(exp.members)


def evaluate(exp: Expectation, viols: list[dict]) -> dict:
    hit = [v for v in viols if exp.rule and matches(v, exp)]
    extra = [v for v in viols if v not in hit]
    return {"matched": int(bool(hit)),
            "sev_ok": int(any(v["severity"] == exp.severity for v in hit)),
            "n_extra": len(extra),
            "extra_rules": "|".join(sorted(v["rule"] for v in extra)),
            "rules": "|".join(sorted(v["rule"] for v in viols)),
            "severities": "|".join(sorted(v["severity"] for v in viols)),
            "blind_block": int(bool(viols))}


class Runner:
    def __init__(self, a, adp: adapters.Adapter, workdir: Path):
        self.a, self.adp, self.workdir = a, adp, workdir

    def gate(self, template: str, canonical: dict, ctx, tag: str, baseline: dict | None = None):
        path = self.workdir / f"{tag}.json"
        self.adp.save(canonical, ctx, path)
        fmt = {"descriptor": str(path)}
        if baseline is not None:
            bpath = self.workdir / f"{tag}.baseline.json"
            self.adp.save(baseline, ctx, bpath)
            fmt["baseline"] = str(bpath)
        cmd = shlex.split(template.format(**fmt))
        t0 = time.perf_counter()
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=self.a.timeout)
        wall = time.perf_counter() - t0
        viols = self.adp.parse_report(proc)
        if not self.a.keep:
            path.unlink(missing_ok=True)
            if baseline is not None:
                Path(fmt["baseline"]).unlink(missing_ok=True)
        return proc.returncode, viols, wall

    def row(self, cfg, profile, kind, exp: Expectation, variant, code, viols, wall):
        return {"config": cfg, "profile": profile, "kind": kind, "operator": exp.operator,
                "variant": variant, "exp_rule": exp.rule or "", "exp_severity": exp.severity or "",
                "exp_block": int(exp.block), "detectable": int(exp.detectable),
                "exit_code": code, "n_viol": len(viols), **evaluate(exp, viols),
                "wall_s": f"{wall:.4f}"}

    def jobs_for(self, cfg_path: Path):
        canonical, ctx = self.adp.load(cfg_path)
        cfg = cfg_path.stem
        profile = cfg.rsplit("_s", 1)[0]
        yield lambda: self._one(cfg, profile, "clean", canonical, ctx, Expectation("clean", "clean"), 0)
        for op in self.a.operators:
            for v in range(self.a.variants):
                yield lambda op=op, v=v: self._mutant(cfg, profile, canonical, ctx, op, v)
        if self.a.delta_cmd:
            for v in range(self.a.delta_variants):
                yield lambda v=v: self._delta(cfg, profile, canonical, ctx, v)

    def _mutant(self, cfg, profile, canonical, ctx, op, v):
        res = operators.apply(op, canonical, seed_of(cfg, op, v))
        if res is None:  # no eligible target in this descriptor
            return []
        mutated, exp = res
        return self._one(cfg, profile, exp.kind, mutated, ctx, exp, v)

    def _one(self, cfg, profile, kind, desc, ctx, exp, v):
        code, viols, wall = self.gate(self.a.gate_cmd, desc, ctx, f"{cfg}.{exp.operator}.{v}")
        return [self.row(cfg, profile, kind, exp, v, code, viols, wall)]

    def _delta(self, cfg, profile, canonical, ctx, v):
        """RQ3b: a baseline carrying legacy debt, with and without one new fault."""
        rng = random.Random(seed_of(cfg, "delta", v))
        implemented = [o for o in self.a.operators
                       if operators.REGISTRY[o].__module__.endswith("faults")
                       and o not in ("core_mask_overlap", "field_schema_mismatch")]
        debt, debt_entities = canonical, set()
        for k in range(self.a.debt):
            res = operators.apply(rng.choice(implemented), debt, rng.getrandbits(32))
            if res:
                debt, e = res
                debt_entities |= {e.entity, *e.members}
        tag = f"{cfg}.delta.{v}"
        rows = []
        code, viols, wall = self.gate(self.a.gate_cmd, debt, ctx, tag + ".abs")
        rows.append(self.row(cfg, profile, "debt_absolute", Expectation("debt_only", "debt_absolute"),
                             v, code, viols, wall))
        code, viols, wall = self.gate(self.a.delta_cmd, debt, ctx, tag + ".delta", baseline=debt)
        rows.append(self.row(cfg, profile, "debt_delta", Expectation("debt_only", "debt_delta"),
                             v, code, viols, wall))
        for attempt in range(20):
            res = operators.apply(rng.choice(implemented), debt, rng.getrandbits(32))
            if res and not ({res[1].entity, *res[1].members} & debt_entities):
                cand, exp = res
                code, viols, wall = self.gate(self.a.delta_cmd, cand, ctx, tag + ".new", baseline=debt)
                rows.append(self.row(cfg, profile, "delta_new", exp, v, code, viols, wall))
                break
        return rows


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--configs", required=True, help="directory of clean descriptors (*.json)")
    ap.add_argument("--gate-cmd", required=True, help='command template with {descriptor}')
    ap.add_argument("--delta-cmd", help="delta-aware gate template with {descriptor} and {baseline}")
    ap.add_argument("--adapter", default="adapter:CanonicalJson")
    ap.add_argument("--operators", nargs="+", default=list(operators.REGISTRY))
    ap.add_argument("--variants", type=int, default=50)
    ap.add_argument("--delta-variants", type=int, default=20)
    ap.add_argument("--debt", type=int, default=3, help="legacy violations seeded into the RQ3 baseline")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--timeout", type=float, default=600)
    ap.add_argument("--keep", action="store_true", help="keep mutated descriptors in --workdir")
    ap.add_argument("--workdir", help="where mutated descriptors are written (default: temp dir)")
    ap.add_argument("--out", default="out/results.csv")
    a = ap.parse_args(argv)

    configs = sorted(Path(a.configs).glob("*.json"))
    if not configs:
        sys.exit(f"no *.json descriptors in {a.configs}")
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(a.workdir or tmp)
        workdir.mkdir(parents=True, exist_ok=True)
        runner = Runner(a, adapters.resolve(a.adapter), workdir)
        jobs = [j for c in configs for j in runner.jobs_for(c)]
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        with open(a.out, "w", newline="") as fh, ThreadPoolExecutor(a.jobs) as pool:
            w = csv.DictWriter(fh, FIELDS)
            w.writeheader()
            for i, rows in enumerate(pool.map(lambda j: j(), jobs), 1):
                w.writerows(rows)
                if i % 200 == 0:
                    print(f"{i}/{len(jobs)} gate runs", file=sys.stderr)
    print(json.dumps({"configs": len(configs), "jobs": len(jobs), "out": a.out}))


if __name__ == "__main__":
    main()
