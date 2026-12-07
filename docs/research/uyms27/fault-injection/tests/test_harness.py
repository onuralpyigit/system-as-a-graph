import json
import random
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "toy"))

import analyze  # noqa: E402
import model  # noqa: E402
import operators  # noqa: E402
import run  # noqa: E402
from generate import PROFILES, generate  # noqa: E402
from toy_gate import audit, main as gate_main  # noqa: E402

CONFIGS = [generate(p, s) for p in ("small", "medium") for s in range(2)]
FAULTS = [n for n, f in operators.REGISTRY.items() if f.__module__.endswith("faults")]
BENIGN = [n for n, f in operators.REGISTRY.items() if f.__module__.endswith("benign")]


@pytest.mark.parametrize("profile", list(PROFILES))
def test_generated_configs_are_clean(profile):
    for seed in range(3):
        assert audit(generate(profile, seed)) == []


def test_generator_is_deterministic():
    assert generate("small", 7) == generate("small", 7)


@pytest.mark.parametrize("op", FAULTS)
def test_fault_operators_match_toy_gate(op):
    for i, desc in enumerate(CONFIGS):
        for v in range(10):
            res = operators.apply(op, desc, i * 100 + v)
            assert res is not None, op
            mutated, exp = res
            viols = audit(mutated)
            hit = [x for x in viols if run.matches(x, exp)]
            if exp.detectable:
                assert hit, (op, exp, viols)
                assert all(x["severity"] == exp.severity for x in hit)
                assert not [x for x in viols if x not in hit], (op, viols)
            else:  # specified-only capability: the implemented catalog stays silent
                assert viols == [], (op, viols)


@pytest.mark.parametrize("op", BENIGN)
def test_benign_operators_are_not_flagged(op):
    for i, desc in enumerate(CONFIGS):
        for v in range(10):
            res = operators.apply(op, desc, i * 100 + v)
            assert res is not None, op
            assert audit(res[0]) == [], op


def test_operators_do_not_mutate_input():
    desc = CONFIGS[0]
    snapshot = json.dumps(desc, sort_keys=True)
    for op in operators.REGISTRY:
        operators.apply(op, desc, 1)
    assert json.dumps(desc, sort_keys=True) == snapshot


def test_tarjan_finds_two_cycle_and_ignores_dag():
    assert model.tarjan_scc({"a": {"b"}, "b": {"a"}, "c": {"a"}}) == [["a", "b"]]
    assert model.tarjan_scc({"a": {"b"}, "b": {"c"}, "c": set()}) == []


def test_gate_exit_codes_and_delta(tmp_path, capsys):
    desc = CONFIGS[0]
    clean = tmp_path / "clean.json"
    clean.write_text(json.dumps(desc))
    assert gate_main([str(clean)]) == 0

    rng = random.Random(3)
    for _ in range(50):  # find an S1/S2 fault
        mutated, exp = operators.REGISTRY["durability_downgrade"](desc, rng)
        if exp.block:
            break
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(mutated))
    assert gate_main([str(bad)]) == 1
    assert gate_main([str(bad), "--baseline", str(bad)]) == 0      # known debt only
    assert gate_main([str(bad), "--baseline", str(clean)]) == 1    # new violation
    waivers = tmp_path / "w.json"
    waivers.write_text(json.dumps([{"rule": exp.rule, "entity": exp.entity, "expires": "2999-01-01"}]))
    assert gate_main([str(bad), "--waivers", str(waivers)]) == 0
    broken = tmp_path / "broken.json"
    broken.write_text("{")
    assert gate_main([str(broken)]) == 2
    capsys.readouterr()


def test_wilson_interval():
    lo, hi = analyze.wilson(50, 50)
    assert hi == pytest.approx(1.0) and 0.92 < lo < 0.94
    lo, hi = analyze.wilson(0, 10)
    assert lo == 0.0 and 0.27 < hi < 0.29


def test_end_to_end_with_toy_gate(tmp_path):
    cfgs = tmp_path / "configs"
    cfgs.mkdir()
    (cfgs / "small_s0.json").write_text(json.dumps(generate("small", 0)))
    gate = f"{sys.executable} {ROOT / 'toy' / 'toy_gate.py'} {{descriptor}}"
    out = tmp_path / "results.csv"
    run.main(["--configs", str(cfgs), "--gate-cmd", gate,
              "--delta-cmd", gate + " --baseline {baseline}",
              "--variants", "3", "--delta-variants", "3", "--out", str(out)])
    rows = analyze.load(out)
    summary, tables = analyze.analyze(rows, "test")
    assert summary["recall"] == 1.0
    assert summary["false_positives"] == 0
    assert summary["clean_flagged"] == 0 and summary["benign_flagged"] == 0
    assert summary["miss_detected"] == 0
    deltas = {r["kind"]: r for r in rows if r["kind"].startswith(("debt", "delta"))}
    assert set(deltas) == {"debt_absolute", "debt_delta", "delta_new"}
    assert all(r["exit_code"] == 0 for r in rows if r["kind"] == "debt_delta")
    assert "tab:detection" in tables["tab_detection.tex"]
