"""Round 5 extra public Yahoo data (auto-adjusted) for the uniform same-pool comparison of all 30. Fetched 2026-12-04."""
import yfinance as yf, pandas as pd
T="XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY MSFT AAPL AMZN META BRK-B JPM GOOG JNJ PG XOM V T HD VZ BAC MA DIS INTC CVX MRK".split()
df=yf.download(T,start='2004-01-01',end='2026-12-01',auto_adjust=True,progress=False,threads=False)
df['Close'].to_csv('data/yahoo_extra_close.csv.gz'); df['Open'].to_csv('data/yahoo_extra_open.csv.gz'); print(df['Close'].shape, df['Close'].isna().sum().to_dict())
