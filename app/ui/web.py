import io
import json
from datetime import date

import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

from app.data.yfinance_provider import YFinanceProvider
from app.core.portfolio_engine import PortfolioEngine
from app.core.metrics import MetricsService
from app.core.correlation import CorrelationService
from app.core.plots import PlotService
from datetime import date, timedelta

st.set_page_config(page_title="Investment Analysis Dashboard - S&P500 Stocks", layout="wide")


# Import sp500_tickers csv
def load_sp500_tickers() -> list[str]:
    """
    Load S&P 500 tickers from the CSV file at app/data/sp500_tickers.csv.
    The CSV must contain one ticker per line, with header "Ticker".
    """
    import os, csv

    local_csv = os.path.join(os.path.dirname(__file__), "..", "data", "sp500_tickers.csv")
    tickers: list[str] = []

    if not os.path.exists(local_csv):
        raise FileNotFoundError(f"Ticker CSV not found at {local_csv}. Please place sp500_tickers.csv in app/data/")

    with open(local_csv, "r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)  # skip header row
        for row in reader:
            if row and row[0].strip():
                tickers.append(row[0].strip().upper())

    return tickers


# RESET BUTTON
if "reset_nonce" not in st.session_state:
    st.session_state.reset_nonce = 0

def reset_form():
    # Clear cached downloads
    st.cache_data.clear()
    # Bump nonce so all widget keys change and remount with defaults
    st.session_state.reset_nonce += 1
    # Drop previous widget values (old keys)
    for key in list(st.session_state.keys()):
        if key.startswith("ticker_") or key.startswith("usd_") or key.startswith("num_stocks_") \
           or key.startswith("start_") or key.startswith("end_") or key.startswith("rf_"):
            st.session_state.pop(key, None)         



@st.cache_data(show_spinner=False, ttl=3600)
def fetch_prices_cached(tickers, start_str, end_str):
    provider = YFinanceProvider()
    return provider.get_history(tickers, start_date=start_str, end_date=end_str)

# APP
def run_app():
    st.title("Investment Analysis Dashboard - S&P500 Stocks")

    # Sidebar inputs
    with st.sidebar:
        st.markdown("## INPUTS")
        st.divider()

        nonce = st.session_state.reset_nonce

        # 1) number of stocks
        num_stocks = st.number_input(
            "Number of stocks in your portfolio",
            min_value=1, max_value=20, value=1, step=1, key=f"num_stocks_{nonce}"
        )

        # 2) dynamic rows
        sp500 = load_sp500_tickers()
        st.markdown("#### Ticker & Value (USD)")
        allocations = {}
        for i in range(int(num_stocks)):
            c1, c2 = st.columns([1, 1])
            with c1:
                ticker = st.selectbox(
                    f"Ticker {i+1}",
                    options=[""] + sp500, 
                    index=0,
                    key=f"ticker_{i}_{nonce}",
                    help="Type to search the S&P 500 list"
                )
            with c2:
                usd = st.number_input(
                    f"Value (USD) {i+1}",
                    min_value=0.0, value=0.0, step=10.0,
                    key=f"usd_{i}_{nonce}"
                )
            if ticker:
                allocations[ticker] = float(usd)

        # 3) dates (max = yesterday)
        from datetime import date, timedelta
        max_date = date.today() - timedelta(days=1)
        start = st.date_input("Start date", value=max_date - timedelta(days=180),
                            max_value=max_date, key=f"start_{nonce}")
        end   = st.date_input("End date", value=max_date,
                            max_value=max_date, key=f"end_{nonce}")

        # 4) benchmark fixed
        benchmark = "SPY"
        st.text_input("Benchmark", value=benchmark, disabled=True)

        # 5) risk-free rate (> 0) — start at 0.0 so reset looks blank-ish; we’ll validate > 0 before run
        rf = st.number_input("Risk-free rate (annual, %)", min_value=0.0, value=0.0, step=0.10, key=f"rf_{nonce}")

        run   = st.button("Run analysis")
        reset = st.button("Reset form", on_click=reset_form)


    if reset:
        reset_form()
        st.rerun()

    if not run:
        st.info("Set your inputs on the left, then click **Run analysis**.")
        return

    # VALIDATION
    if start >= end:
        st.error("Start date must be before end date.")
        return
    if any(v <= 0 for v in allocations.values()):
        st.error("All USD values must be greater than 0.")
        return
    if end >= date.today():
        st.error("End date cannot be today or in the future.")
        return
    if rf <= 0:
        st.error("Risk-free rate must be strictly greater than 0%.")
        return

    tickers = list(allocations.keys())
    start_str, end_str = str(start), str(end)
    rf_annual = rf / 100.0
    benchmark = "SPY"

    try:
        prices = fetch_prices_cached(tickers, start_str, end_str)
    except Exception as e:
        st.error(f"Could not download data for {tickers}. Details: {e}")
        return

    if prices is None or prices.empty:
        st.warning("No price data returned for the selected date range. Try different dates.")
        return

    prices = prices.dropna(axis=1, how="all")
    missing = set(tickers) - set(prices.columns)
    if missing:
        st.warning(f"No data for: {', '.join(sorted(missing))}. They will be ignored.")
        for m in missing:
            allocations.pop(m, None)
        tickers = list(allocations.keys())

    prices = prices.dropna(how="any")
    if len(tickers) == 0:
        st.error("No valid tickers remain. Please adjust your inputs.")
        return
    if len(prices) < 2:
        st.warning("Not enough overlapping data points after alignment. Try a wider date range.")
        return

    # Benchmark (optional)
    bench_df = None
    try:
        tmp = fetch_prices_cached([benchmark], start_str, end_str)
        if benchmark in tmp.columns:
            bench_df = tmp
        else:
            st.warning(f"Benchmark '{benchmark}' has no data in this range. Using portfolio-only results.")
    except Exception:
        st.warning(f"Could not fetch benchmark '{benchmark}'. Using portfolio-only results.")

    # PORTFOLIO ENGINE
    engine = PortfolioEngine(prices, allocations)
    result = engine.build_timeseries()
    equity = result["equity_curve"]
    rets = result["returns"].dropna()

    # METRICS
    metrics = MetricsService.compute(rets, equity, rf_annual=rf / 100.0)

    # CORRELATION
    corr_matrix = CorrelationService.correlation_matrix(prices)
    port_vs_bench = None
    bench_equity = None
    if bench_df is not None:
        port_vs_bench = CorrelationService.portfolio_vs_benchmark(rets, bench_df[benchmark])
        bench_equity = bench_df[benchmark]

    # ============================================
    # SECTION 1: Initial Portfolio Snapshot
    # ============================================
    st.subheader("Initial Portfolio Snapshot")

    init_prices = prices.iloc[0]
    init_rows = []
    for t, usd in allocations.items():
        shares = usd / float(init_prices[t])
        init_rows.append(
            {"Ticker": t, "USD invested": usd, "Start price": float(init_prices[t]), "Approx. shares": shares}
        )
    init_df = pd.DataFrame(init_rows).set_index("Ticker")

    st.caption("Initial conditions of the portfolio")
    st.dataframe(
        init_df.style.format({
            "USD invested": "${:,.2f}",
            "Start price": "${:,.2f}",
            "Approx. shares": "{:.4f}"
        }),
    width="stretch"
    )

    start_weights = pd.Series(result["weights_start"], name="Weight Start").sort_values(ascending=False)
    col_left, col_right = st.columns([1, 2])
    with col_left:
        st.caption("Pie Chart of the Weight Start")
        st.image(PlotService.pie_chart(start_weights), width=300)

    with col_right:
        st.caption("Key Metrics")
        nice = {
            "Annualized Volatility": metrics.get("vol_ann", 0.0),
            "Sharpe Ratio": metrics.get("sharpe", 0.0),
            "Sortino Ratio": metrics.get("sortino", 0.0),
            "Max Drawdown": metrics.get("max_drawdown", 0.0),
            "Downside Deviation (daily)": metrics.get("downside_dev", 0.0),
            "CAGR": metrics.get("cagr", 0.0),
        }
        st.table(pd.Series(nice).to_frame("Value").style.format({"Value": "{:.4f}"}))

    # ============================================
    # SECTION 2: End Portfolio Snapshot
    # ============================================
    st.subheader("End Portfolio Snapshot")

    end_prices = prices.iloc[-1]
    end_rows = []
    for t, usd in allocations.items():
        shares = usd / float(init_prices[t])  # buy & hold → same shares
        current_value = shares * float(end_prices[t])
        end_rows.append(
            {"Ticker": t, "Current Value": current_value, "End price": float(end_prices[t]), "Approx. shares": shares}
        )
    end_df = pd.DataFrame(end_rows).set_index("Ticker")

    st.caption("Current conditions of the portfolio")
    st.dataframe(
        end_df.style.format({
            "Current Value": "${:,.2f}",
            "End price": "${:,.2f}",
            "Approx. shares": "{:.4f}"
        }),
        width="stretch"
    )

    end_weights = pd.Series(result["weights_end"], name="Weight End").sort_values(ascending=False)
    col_left2, col_right2 = st.columns([1, 1])

    with col_left2:
        st.caption("Pie Chart of the Weight End")
        st.image(PlotService.pie_chart(end_weights), width=300)

    with col_right2:
        st.caption("Correlation Heatmap")
        st.image(PlotService.corr_heatmap_fig(corr_matrix), width=300)

    # ============================================
    # SECTION 3: Portfolio Performance
    # ============================================
    st.subheader("Portfolio Performance")

    colP1, colP2 = st.columns(2)
    with colP1:
        fig = PlotService.equity_curve_fig(equity)
        st.pyplot(fig, width="stretch")

    with colP2:
        if bench_equity is not None:
            fig = PlotService.equity_vs_benchmark_fig(equity, bench_equity, bench_label=benchmark)
            st.pyplot(fig, width="stretch")
        else:
            st.info("Benchmark not available — skipping normalized comparison chart.")

if __name__ == "__main__":
    run_app()

