"""Cross-check the numpy port (qfwd.bps + qfwd.optim) against strategy 587's own functions.

Run ONLY with the interpreter that has scipy (read-only use):
    python3 scripts/crosscheck_author587.py
It imports the byte-identical author copy in ../quant_review5/repo_copy/587/ as a library (nothing edited) and reads
its existing data_cache (it refuses to run if the cache file is missing, so it never downloads or writes there).
Writes results/crosscheck_587.json only."""
import sys, os, json, importlib.util, time
import numpy as np, pandas as pd, yaml
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from qfwd import bps, optim, tdist, signals
WD = os.path.abspath(os.path.join(ROOT, "..", "quant_review5", "repo_copy", "587"))
fn = [f for f in os.listdir(WD) if f.endswith(".py")][0]
cwd = os.getcwd(); os.chdir(WD)
spec = importlib.util.spec_from_file_location("s587", os.path.join(WD, fn)); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
cfg = yaml.safe_load(m._CONFIG_YAML); U = cfg["universe"]; D = {k: pd.Timestamp(v) for k, v in cfg["dates"].items()}
mc = cfg["model"]; model = m.Model(**(mc | {"ar_orders": tuple(mc["ar_orders"])})); ex = m.Execution(**cfg["execution"])
if not any(f.startswith("quotes_") for f in os.listdir(os.path.join(WD, "data_cache"))):
    sys.exit("author cache missing: refusing to download into the read-only copy")
quotes, stamp, sha = m.load_quotes([*U, "BIL"], D["data_start"], D["sample_end"])
os.chdir(cwd)
opens, closes, dist, gross = m.split_adjusted_panels(quotes)
schedule = m.scheduled_signals(opens.index, D["sample_start"], ex.lag_sessions)
t0 = time.time(); a_targets = m.model_targets(gross[U], schedule, model); t_author = time.time() - t0
P = bps.BPSParams(**{k: (tuple(v) if k == "ar_orders" else v) for k, v in mc.items()})
# 1) identical monthly input -> port
monthly = gross[U].groupby(gross.index.to_period("M")).prod(min_count=1) - 1
monthly = monthly.iloc[1:]
end_dates = gross.index.to_series().groupby(gross.index.to_period("M")).last()
fac = bps.tail_factor(P)
t0 = time.time(); res = bps.run_filter(monthly.to_numpy(), P); t_port = time.time() - t0
port, mean_cov = {}, {}
for row, mean, cov, ready in res:
    day = end_dates.loc[monthly.index[row]]
    if day in schedule and ready:
        port[schedule[day]] = optim.tail_weights(mean, cov, fac, P.max_weight)
        mean_cov[schedule[day]] = (mean, cov)
common = sorted(set(port) & set(a_targets))
dw = np.array([np.abs(port[d] - a_targets[d]).max() for d in common])
# 2) same mean/cov -> author SLSQP vs port optimiser (objective comparison)
obj = lambda w, mu, S: -w @ mu + fac * np.sqrt(w @ S @ w)
dobj = np.array([obj(port[d], *mean_cov[d]) - obj(a_targets[d], *mean_cov[d]) for d in common])
# 3) qredo snapshot (adjclose) monthly returns vs author's distribution-based monthly returns
snap = pd.read_csv(os.path.join(ROOT, "..", "quant_redo", "data", "yahoo_adjclose.csv.gz"), index_col=0, parse_dates=True)[U]
mon_snap = signals.monthly_total_returns(snap.loc[:"2025-12-31"])
mon_auth = monthly.loc[:"2025-12"]
ci = mon_snap.index.intersection(mon_auth.index)
dmon = float(np.abs(mon_snap.loc[ci].to_numpy() - mon_auth.loc[ci].to_numpy()).max())
# 4) port on snapshot data vs author targets
fills = pd.DatetimeIndex(common)
snap_full = signals.full_weights_table(snap.loc[:"2025-12-31"], fills, P)
dws = np.array([np.abs(snap_full[d] - a_targets[d]).max() for d in common])
out = dict(author_cache_sha256=sha, author_fetched_at=stamp, n_fills=len(common), first=str(common[0].date()), last=str(common[-1].date()),
           tail_factor=fac, scipy_t_ppf=float(m.student_t.ppf(P.cvar_confidence, P.student_df)), port_t_ppf=tdist.ppf(P.cvar_confidence, P.student_df),
           same_input_max_abs_weight_diff=float(dw.max()), same_input_median_abs_weight_diff=float(np.median(dw)),
           port_minus_author_objective_max=float(dobj.max()), port_minus_author_objective_min=float(dobj.min()),
           monthly_return_max_abs_diff_snapshot_vs_author=dmon, n_months_compared=len(ci),
           snapshot_pipeline_max_abs_weight_diff=float(dws.max()), snapshot_pipeline_mean_abs_weight_diff=float(dws.mean()),
           snapshot_pipeline_p95_abs_weight_diff=float(np.percentile(dws, 95)),
           seconds_author=t_author, seconds_port_filter=t_port)
os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
# small fixtures for tests/test_crosscheck_587.py (author's monthly input and author's SLSQP targets)
fx = os.path.join(ROOT, "tests", "fixtures"); os.makedirs(fx, exist_ok=True)
mo = monthly.copy(); mo.index = mo.index.astype(str); mo.to_csv(os.path.join(fx, "author587_monthly.csv"), float_format="%.17g")
pd.DataFrame({d.strftime("%Y-%m-%d"): a_targets[d] for d in common}, index=U).T.to_csv(os.path.join(fx, "author587_targets.csv"), float_format="%.17g")
pd.Series({d.strftime("%Y-%m-%d"): str(end_dates.loc[monthly.index[r]].date()) for r, *_ in res for d in [schedule.get(end_dates.loc[monthly.index[r]])] if d is not None}).to_csv(os.path.join(fx, "author587_fill_to_signal.csv"))
json.dump(out, open(os.path.join(ROOT, "results", "crosscheck_587.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
