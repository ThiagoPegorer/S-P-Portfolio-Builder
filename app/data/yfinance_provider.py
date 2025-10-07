import pandas as pd
import yfinance as yf
from .provider import PriceProvider

class YFinanceProvider(PriceProvider):
    def get_history(self, tickers, start_date, end_date):
        data = yf.download(tickers, start=start_date, end=end_date, progress=False)

        # Case 1: MultiIndex columns (multiple tickers)
        if isinstance(data.columns, pd.MultiIndex):
            if "Adj Close" in data.columns.get_level_values(0):
                return data["Adj Close"]
            if "Close" in data.columns.get_level_values(0):
                return data["Close"]

        # Case 2: Single ticker (flat columns)
        if "Adj Close" in data.columns:
            return data[["Adj Close"]].rename(columns={"Adj Close": tickers[0]})
        if "Close" in data.columns:
            return data[["Close"]].rename(columns={"Close": tickers[0]})

        raise ValueError("No 'Close' or 'Adj Close' found in Yahoo Finance data")



