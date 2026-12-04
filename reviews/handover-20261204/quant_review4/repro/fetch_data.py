"""Round 4. Public free data only: Yahoo daily (auto-adjusted total-return closes and opens). Fetched 2026-12-04."""
import yfinance as yf, pandas as pd, time
T=sorted(set("SPY QQQ GLD SLV USO SHY BIL TLT DBC XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY IXN IXG IXC IXJ RXI EXI ^VIX".split()))
for k in range(4):
    try:
        df=yf.download(T,start='2004-01-01',end='2026-12-01',auto_adjust=True,progress=False,threads=False); break
    except Exception as e: print('retry',e); time.sleep(30)
c=df['Close'];o=df['Open']
c.to_csv('data/yahoo_adjclose.csv.gz'); o.to_csv('data/yahoo_adjopen.csv.gz')
print(c.shape, c.index[0], c.index[-1]); print(c.isna().sum().to_dict())
