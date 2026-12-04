import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def _run(*args):
    return subprocess.run([sys.executable, "-m", "qredo", *args], cwd=ROOT, capture_output=True, text=True)


def test_power_cli_matches_plan():
    out = _run("power", "--sharpe", "0.6", "--N", "540")
    assert out.returncode == 0, out.stderr
    assert abs(json.loads(out.stdout)["years"] - 39) < 1


def test_register_log_check_cli(tmp_path):
    pre = tmp_path / "p.md"
    pre.write_text(open(os.path.join(ROOT, "templates", "prereg_template.md")).read())
    led = str(tmp_path / "trials.csv")
    assert _run("register", "--prereg", str(pre), "--ledger", led).returncode == 0
    r = _run("log", "--prereg", str(pre), "--ledger", led, "--trial", "d1", "--segment", "design", "--sharpe", "0.3", "--p", "0.2")
    assert r.returncode == 0, r.stderr
    r = _run("ledger-check", "--ledger", led)
    assert r.returncode == 0 and json.loads(r.stdout)["N_total"] == 1


def test_snapshot_hash_is_enforced(tmp_path):
    from qredo.data import load_snapshot
    import shutil, pytest
    src = os.path.join(ROOT, "data")
    dst = tmp_path / "snap"; shutil.copytree(src, dst)
    md = load_snapshot(str(dst))
    assert "SPY" in md.close.columns and md.rf.index.is_monotonic_increasing
    with open(dst / "french_daily.csv", "a") as f:
        f.write("2026-12-01,0,0,0,0.5\n")
    with pytest.raises(RuntimeError):
        load_snapshot(str(dst))
