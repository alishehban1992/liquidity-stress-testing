"""Generate a synthetic balance-sheet snapshot used for LCR stress tests.

Outputs portfolio.csv with columns:
    portfolio, exposure_mn, hqla_mn, baseline_roll_30, baseline_roll_60, baseline_roll_90
HQLA = High-Quality Liquid Assets.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from pathlib import Path

RNG = np.random.default_rng(2026)

PORTFOLIOS = [
    "Retail Mortgages", "Auto Loans", "Personal Loans",
    "Credit Cards", "SME Lending", "Commercial RE",
]


def generate_portfolio() -> pd.DataFrame:
    n = len(PORTFOLIOS)
    df = pd.DataFrame(
        {
            "portfolio": PORTFOLIOS,
            "exposure_mn": np.round(RNG.uniform(150, 1200, n), 1),
            # HQLA sized to ~5-10% of exposure (typical for a retail-heavy bank).
            "hqla_mn": np.round(RNG.uniform(20, 90, n), 1),
            "baseline_roll_30": np.round(RNG.uniform(0.02, 0.06, n), 4),
            "baseline_roll_60": np.round(RNG.uniform(0.20, 0.40, n), 4),
            "baseline_roll_90": np.round(RNG.uniform(0.35, 0.55, n), 4),
        }
    )
    return df


def main() -> None:
    out = Path(__file__).resolve().parent
    df = generate_portfolio()
    df.to_csv(out / "portfolio.csv", index=False)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
