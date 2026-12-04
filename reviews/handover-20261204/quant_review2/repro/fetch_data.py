"""Fetch public free data into ./data (Yahoo via yfinance, Ken French daily RF, FRED OVXCLS/DFF). No broker code."""
import io, zipfile, requests, pandas as pd, yfinance as yf
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; D.mkdir(exist_ok=True)
TICK = "SPY IWM EFA EEM IYR QQQ LQD IEF TIP GLD USO DBC FXE BIL SHY AGG".split()
raw = yf.download(TICK, start="2003-01-01", end="2026-11-30", auto_adjust=True, progress=False, threads=False)
raw[["Open", "Close"]].to_csv(D / "yahoo_oc.csv.gz", compression="gzip")
irx = yf.download("^IRX", start="2003-01-01", end="2026-11-30", auto_adjust=False, progress=False, threads=False)
irx["Close"].to_csv(D / "yahoo_irx.csv")
r = requests.get("https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip", timeout=60)
z = zipfile.ZipFile(io.BytesIO(r.content)); txt = z.read(z.namelist()[0]).decode("latin1").splitlines()
rows = [l.split(",") for l in txt if l[:8].strip().isdigit() and len(l.split(",")) >= 5]
ff = pd.DataFrame(rows, columns=["date", "MktRF", "SMB", "HML", "RF"]); ff["date"] = pd.to_datetime(ff["date"], format="%Y%m%d")
ff = ff.set_index("date").astype(float) / 100; ff.to_csv(D / "french_daily.csv")
for sid in ("OVXCLS", "DFF"):
    t = requests.get("https://fred.stlouisfed.org/graph/fredgraph.csv", params={"id": sid, "cosd": "2002-12-01"}, timeout=60).text
    (D / f"fred_{sid}.csv").write_text(t)
print(raw.shape, ff.index[0], ff.index[-1], irx.shape)
