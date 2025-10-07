import pandas as pd

class CorrelationService:
    @staticmethod
    def correlation_matrix(prices: pd.DataFrame) -> pd.DataFrame:
        returns = prices.pct_change().dropna()
        return returns.corr()

    @staticmethod
    def portfolio_vs_benchmark(portfolio_returns: pd.Series, benchmark_prices: pd.Series) -> float:
        benchmark_returns = benchmark_prices.pct_change().dropna()
        aligned = pd.concat([portfolio_returns, benchmark_returns], axis=1).dropna()
        aligned.columns = ["portfolio", "benchmark"]
        return float(aligned.corr().iloc[0, 1])

