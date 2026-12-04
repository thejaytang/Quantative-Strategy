"""Round 5. Public free data only: Yahoo daily auto-adjusted closes/opens (fetched 2026-12-04) + Ken French daily RF (copied from round 4)."""
import yfinance as yf, pandas as pd, time, shutil
shutil.copy('/workspace/handover/quant_review4/repro/data/french_daily.csv','data/french_daily.csv')
T=sorted(set("SPY QQQ IWM DIA MDY EFA EEM IEF TLT AGG LQD MUB VTI VNQ GLD SLV USO DBC BIL SHY".split()))
for k in range(4):
    try:
        df=yf.download(T,start='2004-01-01',end='2026-12-01',auto_adjust=True,progress=False,threads=False); break
    except Exception as e: print('retry',e); time.sleep(30)
df['Close'].to_csv('data/yahoo_adjclose.csv.gz'); df['Open'].to_csv('data/yahoo_adjopen.csv.gz')
print(df['Close'].shape, df.index[0], df.index[-1]); print(df['Close'].isna().sum().to_dict())
