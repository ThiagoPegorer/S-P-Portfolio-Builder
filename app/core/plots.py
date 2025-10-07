from __future__ import annotations
import io
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


class PlotService:
    @staticmethod
    def _transparent(ax: plt.Axes):
        fig = ax.figure
        fig.patch.set_alpha(0.0)     
        ax.set_facecolor("none")     

    @staticmethod
    def _style_axes(ax: plt.Axes, title: str | None = None):
        if title:
            ax.set_title(title, color="white")
        ax.tick_params(colors="white")
        ax.xaxis.label.set_color("white")
        ax.yaxis.label.set_color("white")
        for spine in ax.spines.values():
            spine.set_color("white")

    @staticmethod
    def pie_chart(series: pd.Series) -> io.BytesIO:
        fig, ax = plt.subplots(figsize=(2.8, 2.8))
        PlotService._transparent(ax)

        wedges, texts, autotexts = ax.pie(
            series.values,
            labels=series.index.tolist(),
            autopct="%1.1f%%",
            startangle=90,
        )

        # white labels and percentages
        for t in texts:
            t.set_color("white")
        for t in autotexts:
            t.set_color("white")

        PlotService._style_axes(ax)
        ax.axis("equal")
        fig.tight_layout()

        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight", transparent=True, dpi=200)
        buf.seek(0)
        plt.close(fig)
        return buf

    @staticmethod
    def corr_heatmap_fig(corr_df: pd.DataFrame) -> io.BytesIO:
        fig, ax = plt.subplots(figsize=(2.8, 2.8))
        PlotService._transparent(ax)

        im = ax.imshow(corr_df.values, vmin=-1, vmax=1, cmap="RdYlGn")

        # add numbers in each cell (white text)
        n = len(corr_df)
        for i in range(n):
            for j in range(n):
                ax.text(j, i, f"{corr_df.iloc[i, j]:.2f}", ha="center", va="center", color="white", fontsize=8)

        ax.set_xticks(range(n))
        ax.set_yticks(range(n))
        ax.set_xticklabels(corr_df.columns, rotation=45, ha="right", color="white", fontsize=8)
        ax.set_yticklabels(corr_df.index, color="white", fontsize=8)

        PlotService._style_axes(ax)
        fig.tight_layout()

        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight", transparent=True, dpi=200)
        buf.seek(0)
        plt.close(fig)
        return buf

    @staticmethod
    def equity_curve_fig(equity: pd.Series) -> plt.Figure:
        fig, ax = plt.subplots(figsize=(8, 4))
        PlotService._transparent(ax)

        ax.plot(equity.index, equity.values)
        ax.set_xlabel("Date")
        ax.set_ylabel("Value (USD)")
        PlotService._style_axes(ax, "Portfolio Equity Curve")

        fig.tight_layout()
        return fig
   
    @staticmethod
    def equity_vs_benchmark_fig(
        port_equity: pd.Series,
        bench_equity: pd.Series,
        bench_label: str = "Benchmark",
    ) -> plt.Figure:
        aligned = pd.concat([port_equity, bench_equity], axis=1).dropna()
        aligned.columns = ["Portfolio", bench_label]
        norm = aligned / aligned.iloc[0] * 100.0

        fig, ax = plt.subplots(figsize=(8, 4))
        PlotService._transparent(ax)

        ax.plot(norm.index, norm["Portfolio"].values, label="Portfolio")
        ax.plot(norm.index, norm[bench_label].values, label=bench_label)
        ax.set_xlabel("Date")
        ax.set_ylabel("Index (Start = 100)")
        PlotService._style_axes(ax, "Normalized Equity: Portfolio vs Benchmark")

        # white legend
        leg = ax.legend()
        for t in leg.get_texts():
            t.set_color("white")

        fig.tight_layout()
        return fig

