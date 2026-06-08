"""Liquidity Stress Testing — interactive heatmap.

Run: streamlit run app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.append(str(Path(__file__).parent))
from src.lcr import apply_shock, portfolio_summary, scenario_grid

DATA_PATH = Path(__file__).parent / "data" / "portfolio.csv"

st.set_page_config(page_title="Liquidity Stress Testing", page_icon="LS", layout="wide")


@st.cache_data(show_spinner=False)
def load() -> pd.DataFrame:
    if not DATA_PATH.exists():
        st.error("Run: `python data/generate_data.py`")
        st.stop()
    return pd.read_csv(DATA_PATH)


def main() -> None:
    st.title("Liquidity Stress Testing — LCR Impact of Delinquency Shocks")
    st.caption(
        "Projects how worsening 30/60/90-day delinquency translates into Net Cash Outflows and "
        "moves the Liquidity Coverage Ratio (Basel III, target ≥ 100%)."
    )

    portfolio = load()

    with st.sidebar:
        st.header("Stress parameters")
        shock_30 = st.slider("30-DPD roll shock (pp)", 0.0, 0.20, 0.04, 0.01)
        shock_60 = st.slider("60-DPD roll shock (pp)", 0.0, 0.30, 0.05, 0.01)
        shock_90 = st.slider("90-DPD roll shock (pp)", 0.0, 0.30, 0.05, 0.01)
        haircut = st.slider("HQLA haircut (fraction)", 0.0, 0.40, 0.10, 0.05)

    stressed = apply_shock(portfolio, shock_30, shock_60, shock_90, haircut)
    summary = portfolio_summary(stressed)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Exposure", f"${summary['total_exposure_mn']} M")
    c2.metric("Stressed HQLA", f"${summary['total_hqla_mn']} M")
    c3.metric("Net Cash Outflow", f"${summary['total_nco_mn']} M")
    c4.metric(
        "Portfolio LCR",
        f"{summary['portfolio_lcr']*100:.0f}%",
        delta="BREACH" if summary["breach"] else "Above 100%",
        delta_color="inverse" if summary["breach"] else "normal",
    )

    st.divider()

    st.subheader("Liquidity Heatmap — LCR across stress scenarios")
    grid = scenario_grid(portfolio)
    pivot = grid.pivot(index="delinq_shock_pp", columns="hqla_haircut", values="lcr")
    heat = go.Figure(
        data=go.Heatmap(
            z=(pivot.values * 100).round(0),
            x=[f"{int(c*100)}%" for c in pivot.columns],
            y=[f"+{int(r*100)}pp" for r in pivot.index],
            colorscale="RdYlGn",
            zmin=50, zmax=200,
            text=(pivot.values * 100).round(0).astype(int),
            texttemplate="%{text}",
            colorbar=dict(title="LCR %"),
        )
    )
    heat.update_layout(
        xaxis_title="HQLA haircut",
        yaxis_title="Delinquency shock (added to baseline)",
        height=460,
    )
    st.plotly_chart(heat, use_container_width=True)
    st.caption("Green ≥ 100% (compliant) · Red < 100% (breach)")

    st.subheader("Per-portfolio impact under current sliders")
    fig = px.bar(
        stressed.sort_values("lcr"),
        x="portfolio",
        y="lcr",
        color="lcr",
        color_continuous_scale="RdYlGn",
        labels={"lcr": "LCR (ratio)"},
    )
    fig.add_hline(y=1.0, line_dash="dash", annotation_text="Regulatory floor (100%)")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(stressed, use_container_width=True)


if __name__ == "__main__":
    main()
