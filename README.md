# Liquidity Stress Testing & LCR Heatmap

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-FF4B4B.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Interactive **Liquidity Coverage Ratio** stress-testing tool. Projects how
deteriorating 30/60/90-day delinquency buckets and HQLA haircuts move the
firm's LCR (Basel III, regulatory floor 100%).

Inspired by the *Loan Delinquency & Liquidity Impact Analysis* project — a
Liquidity Stress Testing module simulating Net Cash Outflows by correlating
historical roll rates with depletion of high-quality liquid assets.

## What you get

- **Live sliders** for 30/60/90-DPD roll-rate shocks and HQLA haircut
- **Portfolio LCR** with breach indicator
- **Liquidity Heatmap** — LCR across a 2-D grid of stress scenarios
- **Per-portfolio LCR** ranking under the current scenario

## Methodology

```
new_30 = exposure * stressed_roll_30
new_60 = new_30  * stressed_roll_60
new_90 = new_60  * stressed_roll_90

NCO   = new_30 * 0.10 + new_60 * 0.25 + new_90 * 0.50   (Basel-style weights)
LCR   = stressed_HQLA / NCO
```

> Weights in `src/lcr.py` are illustrative — calibrate to your institution before any production use.

## Quick start

```bash
git clone https://github.com/alishehban1992/liquidity-stress-testing.git
cd liquidity-stress-testing
pip install -r requirements.txt
python data/generate_data.py
streamlit run app.py
```

## Structure

```
.
├── app.py
├── data/generate_data.py
├── src/lcr.py
├── requirements.txt
└── LICENSE
```

## License

MIT — see [LICENSE](LICENSE).

---

Built by **Shehban Ali** — Data Analytics & Risk Management Consultant.
