import json,sys
r=json.load(open(f"../results_{sys.argv[1]}.json"))
print(r["window"], r["oos_start"])
for k,v in r["series"].items():
    f=v["full"]; print(f"{k:45s} S={f['sharpe']:.3f} Sex={f['sharpe_ex']:.3f} CAGR={f['cagr']:.3f} vol={f['vol']:.3f} mdd={f['mdd']:.3f}", end="")
    if "oos" in v: print(f" | IS Sex={v['is']['sharpe_ex']:.3f} OOS Sex={v['oos']['sharpe_ex']:.3f}")
    else: print()
print(json.dumps(r["tests_default_cost"])); print(json.dumps(r["cost_sensitivity_vs_pool"]))
