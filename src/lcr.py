"""Liquidity Coverage Ratio (LCR) stress-testing module.

Models the impact of delinquency shocks on a bank's LCR by projecting Net Cash
Outflows when 30/60/90-day buckets deteriorate.

LCR = HQLA / Net Cash Outflows over 30 days  (Basel III; target >= 100%).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# Basel III run-off / outflow assumptions used to convert delinquency
# deterioration into Net Cash Outflow (NCO) impact. These are illustrative
# weights only — calibrate to your institution before any production use.
NCO_WEIGHT = {
    "30 DPD": 0.50,   # 50% of newly-30-DPD exposure flows to NCO
    "60 DPD": 0.80,
    "90 DPD": 1.00,
}


def apply_shock(
    portfolio: pd.DataFrame,
    shock_30: float = 0.0,
    shock_60: float = 0.0,
    shock_90: float = 0.0,
    hqla_haircut: float = 0.0,
) -> pd.DataFrame:
    """Apply a roll-rate shock (absolute pp added to baselines) and HQLA haircut.

    Args:
        shock_30/60/90 : percentage-point increase on baseline roll rates
                          (e.g. 0.05 = +5pp).
        hqla_haircut   : fractional reduction in HQLA (e.g. 0.10 = -10%).
    Returns dataframe with stressed roll rates, NCO, HQLA, LCR per portfolio.
    """
    df = portfolio.copy()
    df["stressed_roll_30"] = (df["baseline_roll_30"] + shock_30).clip(0, 1)
    df["stressed_roll_60"] = (df["baseline_roll_60"] + shock_60).clip(0, 1)
    df["stressed_roll_90"] = (df["baseline_roll_90"] + shock_90).clip(0, 1)

    # Flow-of-funds: exposure migrates through buckets
    exp = df["exposure_mn"]
    new_30 = exp * df["stressed_roll_30"]
    new_60 = new_30 * df["stressed_roll_60"]
    new_90 = new_60 * df["stressed_roll_90"]

    df["nco_mn"] = (
        new_30 * NCO_WEIGHT["30 DPD"]
        + new_60 * NCO_WEIGHT["60 DPD"]
        + new_90 * NCO_WEIGHT["90 DPD"]
    ).round(2)
    df["stressed_hqla_mn"] = (df["hqla_mn"] * (1 - hqla_haircut)).round(2)
    df["lcr"] = (df["stressed_hqla_mn"] / df["nco_mn"]).where(df["nco_mn"] > 0, np.inf).round(3)
    return df


def scenario_grid(
    portfolio: pd.DataFrame,
    delinq_shocks: list[float] | None = None,
    hqla_haircuts: list[float] | None = None,
) -> pd.DataFrame:
    """Build a 2-D grid of portfolio-level LCR for varying delinquency shocks
    and HQLA haircuts (used for the heatmap visualisation)."""
    delinq_shocks = delinq_shocks or [0.0, 0.02, 0.04, 0.06, 0.08, 0.10]
    hqla_haircuts = hqla_haircuts or [0.0, 0.05, 0.10, 0.15, 0.20, 0.25]
    rows = []
    for ds in delinq_shocks:
        for hc in hqla_haircuts:
            stressed = apply_shock(portfolio, shock_30=ds, shock_60=ds, shock_90=ds, hqla_haircut=hc)
            total_nco = stressed["nco_mn"].sum()
            total_hqla = stressed["stressed_hqla_mn"].sum()
            lcr = total_hqla / total_nco if total_nco > 0 else np.inf
            rows.append({"delinq_shock_pp": ds, "hqla_haircut": hc, "lcr": round(lcr, 3)})
    return pd.DataFrame(rows)


def portfolio_summary(stressed: pd.DataFrame) -> dict:
    total_nco = stressed["nco_mn"].sum()
    total_hqla = stressed["stressed_hqla_mn"].sum()
    lcr = total_hqla / total_nco if total_nco > 0 else float("inf")
    return {
        "total_exposure_mn": round(stressed["exposure_mn"].sum(), 1),
        "total_hqla_mn": round(total_hqla, 1),
        "total_nco_mn": round(total_nco, 1),
        "portfolio_lcr": round(lcr, 3),
        "breach": lcr < 1.0,
    }
