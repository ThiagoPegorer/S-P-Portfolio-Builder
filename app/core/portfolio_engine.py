import pandas as pd

class PortfolioEngine:
    def __init__(self, prices: pd.DataFrame, allocations_usd: dict):
        self.prices = prices
        self.allocations_usd = allocations_usd
        self.shares = {}

    def build_timeseries(self):
        # Calculate shares from first available prices
        start_prices = self.prices.iloc[0]
        self.shares = {
            ticker: usd / start_prices[ticker]
            for ticker, usd in self.allocations_usd.items()
        }

        # Portfolio daily value 
        portfolio_values = (self.prices * pd.Series(self.shares)).sum(axis=1)

        # Portfolio daily returns
        portfolio_returns = portfolio_values.pct_change().dropna()

        # Start and end weights
        start_val = {t: self.shares[t] * start_prices[t] for t in self.shares}
        end_prices = self.prices.iloc[-1]
        end_val = {t: self.shares[t] * end_prices[t] for t in self.shares}

        start_weights = {t: v / sum(start_val.values()) for t, v in start_val.items()}
        end_weights = {t: v / sum(end_val.values()) for t, v in end_val.items()}

        return {
            "equity_curve": portfolio_values,
            "returns": portfolio_returns,
            "weights_start": start_weights,
            "weights_end": end_weights,
        }

