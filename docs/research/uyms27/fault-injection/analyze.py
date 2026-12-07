#!/usr/bin/env python3
"""Turn results.csv into the LaTeX tables and macros the paper \\input's.

Outputs (in --outdir):
  tab_detection.tex  RQ1: per fault/miss operator detection, severity and gate agreement
  tab_benign.tex     RQ2: false flags and false blocks on clean and benign variants
  tab_rubric.tex     RQ3: severity-aware vs severity-blind gate; delta-aware gating
  macros.tex         headline numbers (\\FIrecall, \\FIprecision, ...)
  summary.json       the same numbers, machine-readable
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

OPS_TR = {
    "durability_downgrade": ("Dayanıklılık düşürme", "RxO"),
    "reliability_downgrade": ("Güvenilirlik düşürme", "RxO"),
    "partition_split": ("PARTITION ayrışması", "PARTITION"),
    "orphan_no_subscribers": ("Abonesiz topic", "Süreklilik"),
    "orphan_no_publishers": ("Yayıncısız topic", "Süreklilik"),
    "schema_name_mismatch": ("Şema adı uyuşmazlığı", "Şema (ad)"),
    "core_overalloc": ("Çekirdek aşımı", "CPU kapasite"),
    "dependency_cycle": ("Bağımlılık döngüsü", "SCC"),
    "core_mask_overlap": ("Çekirdek maskesi çakışması", "Maske (tanımlı)"),
    "field_schema_mismatch": ("Alan düzeyi şema", "Şema (alan, tanımlı)"),
    "qos_upgrade_offered": ("Sunulan QoS yükseltme", "--"),
    "cores_at_capacity": ("Tam kapasite yükleme", "--"),
    "move_app_node": ("Uygulama taşıma", "--"),
    "acyclic_subscription": ("Döngüsüz yeni abonelik", "--"),
    "clean": ("Temiz konfigürasyon", "--"),
}


def order(op: str) -> int:
    return list(OPS_TR).index(op) if op in OPS_TR else len(OPS_TR)


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, mid - half), min(1.0, mid + half)


def pct(k: int, n: int) -> str:
    return "--" if n == 0 else f"{100 * k / n:.1f}"


def pct_ci(k: int, n: int) -> str:
    if n == 0:
        return "--"
    lo, hi = wilson(k, n)
    return f"{100 * k / n:.1f} [{100 * lo:.1f}, {100 * hi:.1f}]"


def load(path: Path) -> list[dict]:
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for k in ("exp_block", "detectable", "exit_code", "n_viol", "matched", "sev_ok",
                  "n_extra", "blind_block"):
            r[k] = int(r[k])
        r["wall_s"] = float(r["wall_s"])
    return rows


def table(header: str, cols: str, body: list[str], caption: str, label: str, env: str = "table") -> str:
    return "\n".join([
        rf"\begin{{{env}}}[t]", r"\centering", rf"\caption{{{caption}}}", rf"\label{{{label}}}",
        r"\footnotesize", rf"\begin{{tabular}}{{{cols}}}", r"\toprule", header + r" \\", r"\midrule",
        *[b + r" \\" for b in body], r"\bottomrule", r"\end{tabular}", rf"\end{{{env}}}", ""])


def analyze(rows: list[dict], source: str) -> tuple[dict, dict]:
    by_op = defaultdict(list)
    for r in rows:
        by_op[(r["kind"], r["operator"])].append(r)

    # RQ1
    det_body, fault_n = [], 0
    for kind in ("fault", "miss"):
        for (k, op), rs in sorted(by_op.items(), key=lambda kv: order(kv[0][1])):
            if k != kind:
                continue
            n = len(rs)
            hit = sum(r["matched"] for r in rs)
            sev = sum(r["sev_ok"] for r in rs if r["matched"])
            gate = sum((r["exit_code"] == 1) == bool(r["exp_block"]) for r in rs)
            name, rule = OPS_TR.get(op, (op, "?"))
            det_body.append(f"{name} & {rule} & {n} & {pct_ci(hit, n)} & {pct(sev, hit)} & {pct(gate, n)}")
            fault_n += n if kind == "fault" else 0

    faults = [r for r in rows if r["kind"] == "fault"]
    misses = [r for r in rows if r["kind"] == "miss"]
    benign = [r for r in rows if r["kind"] in ("benign", "clean")]
    tp = sum(r["matched"] for r in faults + misses)
    fp = sum(r["n_extra"] for r in faults + misses + benign)
    recall_k = sum(r["matched"] for r in faults)

    # RQ2
    ben_body = []
    for (k, op), rs in sorted(by_op.items(), key=lambda kv: (kv[0][0] != "clean", order(kv[0][1]))):
        if k not in ("benign", "clean"):
            continue
        n = len(rs)
        flagged = sum(r["n_viol"] > 0 for r in rs)
        blocked = sum(r["exit_code"] != 0 for r in rs)
        ben_body.append(f"{OPS_TR.get(op, (op,))[0]} & {n} & {pct_ci(flagged, n)} & {pct(blocked, n)}")

    # RQ3a: severity-aware vs blind on injected faults, grouped by expected severity
    rub_body = []
    for sev in ("S1", "S2", "S3"):
        rs = [r for r in faults if r["exp_severity"] == sev and r["matched"]]
        aware = sum(r["exit_code"] == 1 for r in rs)
        blind = sum(r["blind_block"] for r in rs)
        rub_body.append(f"Hata, beklenen {sev} & {len(rs)} & {pct(aware, len(rs))} & {pct(blind, len(rs))}")
    s3 = [r for r in faults if r["exp_severity"] == "S3" and r["matched"]]
    needless = sum(r["blind_block"] for r in s3) - sum(r["exit_code"] == 1 for r in s3)

    # RQ3b: delta-aware gating
    absd = [r for r in rows if r["kind"] == "debt_absolute"]
    deld = [r for r in rows if r["kind"] == "debt_delta"]
    new = [r for r in rows if r["kind"] == "delta_new"]
    new_block = [r for r in new if r["exp_block"]]
    new_pass = [r for r in new if not r["exp_block"]]
    rub_body += [
        r"\midrule Borçlu taban, mutlak kapı & " + f"{len(absd)} & {pct(sum(r['exit_code'] == 1 for r in absd), len(absd))} & {pct(sum(r['blind_block'] for r in absd), len(absd))}",
        f"Borçlu taban, delta kapı & {len(deld)} & {pct(sum(r['exit_code'] == 1 for r in deld), len(deld))} & {pct(sum(r['blind_block'] for r in deld), len(deld))}",
        f"Borç + yeni S1/S2, delta kapı & {len(new_block)} & {pct(sum(r['exit_code'] == 1 for r in new_block), len(new_block))} & {pct(sum(r['blind_block'] for r in new_block), len(new_block))}",
        f"Borç + yeni S3, delta kapı & {len(new_pass)} & {pct(sum(r['exit_code'] == 1 for r in new_pass), len(new_pass))} & {pct(sum(r['blind_block'] for r in new_pass), len(new_pass))}",
    ]

    lo, hi = wilson(recall_k, len(faults))
    prec = tp / (tp + fp) if tp + fp else float("nan")
    clean = [r for r in rows if r["kind"] == "clean"]
    summary = {
        "source": source,
        "configs": len({r["config"] for r in rows}),
        "gate_runs": len(rows),
        "fault_variants": len(faults),
        "recall": recall_k / len(faults) if faults else float("nan"),
        "recall_ci": [lo, hi],
        "precision": prec,
        "false_positives": fp,
        "miss_detected": sum(r["matched"] for r in misses),
        "miss_variants": len(misses),
        "benign_variants": len(benign),
        "benign_flagged": sum(r["n_viol"] > 0 for r in benign),
        "clean_flagged": sum(r["n_viol"] > 0 for r in clean),
        "s3_needless_blind_blocks": needless,
        "s3_matched": len(s3),
        "median_wall_s": sorted(r["wall_s"] for r in rows)[len(rows) // 2] if rows else float("nan"),
    }
    tables = {
        "tab_detection.tex": table(
            r"\textbf{Operatör} & \textbf{Kural} & $n$ & \textbf{Tespit \% [\%95 GA]} & \textbf{Önem \%} & \textbf{Kapı \%}",
            "llrlrr", det_body,
            rf"RQ1: Hata enjeksiyonunda tespit ({source}). Tespit: beklenen kural doğru varlıkta raporlandı. "
            r"Önem: tespit edilenlerde rubrik önemiyle uyum. Kapı: çıkış kodunun rubrik kararıyla uyumu.",
            "tab:detection", env="table*"),
        "tab_benign.tex": table(
            r"\textbf{Değişiklik} & $n$ & \textbf{İhlal \% [\%95 GA]} & \textbf{Engel \%}",
            "lrlr", ben_body,
            rf"RQ2: Temiz ve zararsız (hataya yakın ama geçerli) değişikliklerde yanlış alarm ({source}). "
            r"İhlal: en az bir ihlal raporlanan varyantlar; Engel: kapının durdurduğu varyantlar.",
            "tab:benign"),
        "tab_rubric.tex": table(
            r"\textbf{Durum} & $n$ & \textbf{Rubrikli} & \textbf{Rubriksiz}",
            "lrrr", rub_body,
            rf"RQ3: Önem rubriğinin ve delta-farkında kapının karara etkisi ({source}). "
            r"Sütunlar, rubrikli (yalnız S1/S2'de durduran) ve rubriksiz (her ihlalde durduran) kapının engellediği varyant yüzdesidir.",
            "tab:rubric"),
    }
    return summary, tables


def macros(s: dict) -> str:
    def f(x):
        return "--" if x != x else f"{100 * x:.1f}"
    m = {
        "FIsource": s["source"], "FIconfigs": s["configs"], "FIruns": s["gate_runs"],
        "FIfaults": s["fault_variants"], "FIrecall": f(s["recall"]),
        "FIrecallLo": f(s["recall_ci"][0]), "FIrecallHi": f(s["recall_ci"][1]),
        "FIprecision": f(s["precision"]), "FIfp": s["false_positives"],
        "FImissDetected": s["miss_detected"], "FImissN": s["miss_variants"],
        "FIbenignN": s["benign_variants"], "FIbenignFlagged": s["benign_flagged"],
        "FIcleanFlagged": s["clean_flagged"], "FIneedless": s["s3_needless_blind_blocks"],
        "FIsThreeN": s["s3_matched"], "FImedianWall": f"{s['median_wall_s']:.2f}",
    }
    return "".join(rf"\newcommand{{\{k}}}{{{v}}}" + "\n" for k, v in m.items())


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="out/results.csv")
    ap.add_argument("--outdir", default="out")
    ap.add_argument("--source", default="oyuncak kapı", help="label printed in captions")
    a = ap.parse_args(argv)
    summary, tables = analyze(load(Path(a.results)), a.source)
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for name, tex in tables.items():
        (out / name).write_text(tex)
    (out / "macros.tex").write_text(macros(summary))
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
