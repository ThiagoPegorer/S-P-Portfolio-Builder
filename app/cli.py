import argparse
import pandas as pd

from app.data.yfinance_provider import YFinanceProvider
from app.core.portfolio_engine import PortfolioEngine
from app.core.metrics import MetricsService


def main():
    parser = argparse.ArgumentParser(
        description="CLI for the S&P500 Portfolio Analysis Project"
    )
    parser.add_argument(
        "--tickers",
        nargs="+",
        required=True,
        help="List of tickers (e.g. --tickers AAPL MSFT NVDA)"
    )
    parser.add_argument(
        "--values",
        nargs="+",
        required=True,
        type=float,
        help="Dollar amounts corresponding to each ticker (e.g. --values 500 300 200)"
    )
    parser.add_argument(
        "--start",
        required=True,
        help="Start date (YYYY-MM-DD)"
    )
    parser.add_argument(
        "--end",
        required=True,
        help="End date (YYYY-MM-DD)"
    )
    parser.add_argument(
        "--rf",
        type=float,
        default=0.0,
        help="Annual risk-free rate in percent (e.g. 2.0 for 2%)"
    )

    args = parser.parse_args()

    if len(args.tickers) != len(args.values):
        parser.error("The number of tickers must equal the number of values.")

    allocations = dict(zip(args.tickers, args.values))

    provider = YFinanceProvider()
    prices = provider.get_history(args.tickers, start_date=args.start, end_date=args.end)

    engine = PortfolioEngine(prices, allocations)
    result = engine.build_timeseries()

    equity = result["equity_curve"]
    rets = result["returns"].dropna()

    metrics = MetricsService.compute(rets, equity, rf_annual=args.rf / 100.0)

    print("\n=== Portfolio Metrics ===")
    for k, v in metrics.items():
        print(f"{k:20s}: {v:.4f}")

    print("\n=== Final Portfolio Value ===")
    print(f"{equity.index[-1].date()} : ${equity.iloc[-1]:,.2f}")

    print("\n=== Start Weights ===")
    print(pd.Series(result["weights_start"]).apply(lambda x: f"{x:.2%}"))

    print("\n=== End Weights ===")
    print(pd.Series(result["weights_end"]).apply(lambda x: f"{x:.2%}"))


if __name__ == "__main__":
    main()
