# Fault-injection harness for a SaaG-style CI gate

This is a black-box harness. It injects known architectural misconfigurations
into clean descriptors, runs a gate command on each variant, and measures:

| RQ | Question | Metric |
|---|---|---|
| RQ1 | Detection | Does the gate report the expected rule on the expected entity? |
| RQ2 | False alarms | Does the gate stay silent on clean configurations and on benign near-miss edits? |
| RQ3 | Rubric value | Severity-aware vs. severity-blind gating, and delta-aware gating over a baseline carrying legacy debt |
| RQ4 | Latency | Wall time of each gate run |

It needs Python ≥ 3.10 and the standard library only (`pytest` for the tests).

## Operators

| Kind | Operators | Expected rule |
|---|---|---|
| fault | `durability_downgrade`, `reliability_downgrade` | `RXO_MISMATCH` |
| fault | `partition_split` | `PARTITION_MISMATCH` |
| fault | `orphan_no_subscribers`, `orphan_no_publishers` | `ORPHAN_TOPIC` |
| fault | `schema_name_mismatch` | `SCHEMA_MISMATCH` |
| fault | `core_overalloc` | `CPU_OVERALLOC` |
| fault | `dependency_cycle` | `CYCLE` |
| miss | `core_mask_overlap` | `CORE_MASK_OVERLAP` (specified only, expected miss) |
| miss | `field_schema_mismatch` | `SCHEMA_FIELD_MISMATCH` (specified only, expected miss) |
| benign | `qos_upgrade_offered`, `cores_at_capacity`, `move_app_node`, `acyclic_subscription` | none |

Expected severities follow the S1–S4 rubric in `rubric.py`.

## 1. Reference run with the toy gate (reproducible, no restricted data)

```bash
python toy/generate.py --seeds 3
python run.py --configs out/configs \
  --gate-cmd  "python toy/toy_gate.py {descriptor}" \
  --delta-cmd "python toy/toy_gate.py {descriptor} --baseline {baseline}" \
  --variants 30 --delta-variants 20 --jobs 8
python analyze.py --source "oyuncak kapı"
python -m pytest tests
```

The toy gate implements the same rule catalog the operators target. Its
near-perfect scores therefore **validate the harness**, not the internal
prototype.

## 2. Run against the internal prototype

1. **Clean descriptors.** Generate clean descriptors with the internal generator: 5 platform profiles × 5 seeds. Name them `<profile>_s<seed>.json`. Check that the gate passes each one with exit 0 (any finding is a false positive and will be counted).
2. **Adapter.** Write `my_adapter.py` with `class Internal(adapter.Adapter)`. It needs:
   - `load`: native file → canonical dict plus native context
   - `save`: canonical dict → native file, patching the native context so fields the canonical model does not carry are preserved
   - `rule_map`: internal rule names → canonical names
   - `parse_report`: only if the gate does not print `{"violations": [...]}` JSON on stdout
3. **Run:**
   ```bash
   python run.py --configs /path/to/clean --adapter my_adapter:Internal \
     --gate-cmd  "saag-gate check {descriptor}" \
     --delta-cmd "saag-gate check {descriptor} --baseline {baseline}" \
     --variants 50 --delta-variants 20 --jobs 4 --out out/internal.csv
   python analyze.py --results out/internal.csv --source "iç prototip"
   ```
4. **Share** `out/internal.csv` and the generated `out/*.tex`.

The CSV contains only operator, rule and severity labels, flags, exit codes and timings. It contains **no** entity names or configuration content.

## Outputs

| File | Contents |
|---|---|
| `out/tab_detection.tex`, `out/tab_benign.tex`, `out/tab_rubric.tex` | Tables `\input` by `../paper.tex` |
| `out/macros.tex` | Headline numbers used in the text |
| `out/summary.json` | The same numbers, machine-readable |

## Layout

| File | Role |
|---|---|
| `model.py` | Canonical model helpers: endpoints, DEPENDS_ON, Tarjan SCC |
| `rubric.py` | S1–S4 rubric |
| `operators/` | Fault, miss and benign mutation operators |
| `adapter.py` | Native ⇄ canonical adapter interface |
| `run.py`, `analyze.py` | Runner and analysis |
| `toy/` | Clean-config generator, toy gate, worked example |
| `tests/` | Harness tests |
