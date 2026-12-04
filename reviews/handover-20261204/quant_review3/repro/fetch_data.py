"""Public free data only: Yahoo daily (auto-adjusted total-return closes and opens). Fetched 2026-12-04."""
import yfinance as yf, pandas as pd
T=sorted(set("SPY TLT GLD UUP BIL VNQ IEF AGG AAPL MSFT AMZN NVDA GOOGL TSLA GOOG UNH JNJ XOM BRK-B JPM XLB XLE XLF XLI XLK XLP XLU XLV XLY EFA EEM EWJ EWU EWC LQD TIP DBC".split()))
df=yf.download(T,start='2007-01-01',end='2026-12-01',auto_adjust=True,progress=False,threads=False)
c=df['Close'];o=df['Open']
c.to_csv('data/yahoo_adjclose.csv.gz'); o.to_csv('data/yahoo_adjopen.csv.gz')
print(c.shape, c.index[0], c.index[-1]); print(c.isna().sum().to_dict())
