import numpy as np
import pandas as pd

TRADING_DAYS = 252

class MetricsService:
    @staticmethod
    def max_drawdown(equity: pd.Series) -> float:
        rolling_peak = equity.cummax()
        drawdown = equity / rolling_peak - 1.0
        return float(drawdown.min())

    @staticmethod
    def downside_deviation(returns: pd.Series) -> float:
        downside = returns[returns < 0]
        return float(np.sqrt((downside ** 2).mean()))

    @staticmethod
    def compute(returns: pd.Series, equity: pd.Series, rf_annual: float = 0.0) -> dict:
        if len(returns) < 2:
            return {}

        rf_daily = rf_annual / TRADING_DAYS

        mean_daily = float(returns.mean())
        std_daily = float(returns.std(ddof=0)) 

        vol_ann = std_daily * np.sqrt(TRADING_DAYS) if std_daily > 0 else 0.0
        sharpe = ((mean_daily - rf_daily) / std_daily) * np.sqrt(TRADING_DAYS) if std_daily > 0 else 0.0

        dd = MetricsService.max_drawdown(equity)
        downside_dev = MetricsService.downside_deviation(returns)
        sortino = ((mean_daily - rf_daily) / downside_dev) * np.sqrt(TRADING_DAYS) if downside_dev > 0 else 0.0

        start_val = float(equity.iloc[0])
        end_val = float(equity.iloc[-1])
        n_years = max((equity.index[-1] - equity.index[0]).days / 365.25, 1e-9)
        cagr = (end_val / start_val) ** (1 / n_years) - 1 if start_val > 0 and n_years > 0 else 0.0

        return {
            "vol_ann": vol_ann,
            "sharpe": sharpe,
            "sortino": sortino,
            "max_drawdown": dd,
            "downside_dev": downside_dev,
            "cagr": cagr,
        }
    
