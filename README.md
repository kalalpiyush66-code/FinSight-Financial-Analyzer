# FinSight Financial Analyzer

A financial analysis web app built with Python and Streamlit. It covers investment appraisal (NPV, IRR, payback, ARR) and DCF valuation, taking a business from free cash flow all the way to an intrinsic value per share.

**Live demo:** https://finsight-financial-analyzer-p6ah8iqd9dptvsimeh8ygm.streamlit.app/

*Free-tier apps sleep when unused. If you see a wake-up screen, wait a few seconds.*

---

## Features

### 1. Custom Cash-Flow Analysis

- Enter yearly inflows and outflows, with an optional initial investment
- Calculates NPV, IRR, simple payback and discounted payback
- Shows a full cash-flow schedule with discount factors, plus a chart
- Gives a plain-English accept or reject conclusion based on NPV

### 2. Constant-Growth DCF Valuation

- Forecasts free cash flow with constant growth and an optional terminal value (Gordon Growth)
- **Equity bridge:** converts enterprise value to equity value using debt and cash
- **Intrinsic value per share**, compared with the market price, with an undervalued, fairly valued or overvalued verdict
- Shows how much of the value comes from the terminal value
- **Sensitivity table:** value per share across different discount and growth rates
- Input validation, for example the discount rate must be higher than perpetual growth

### 3. ARR Calculator

- Accounting Rate of Return using average or initial investment
- Optional residual value

---

## Formulas Used

| Item | Formula |
|---|---|
| Discount factor | 1 / (1 + r) to the power t |
| NPV | Sum of all discounted net cash flows, including Year 0 |
| Terminal value | Final-year FCF x (1 + g) / (r - g) |
| Enterprise value | PV of forecast cash flows + PV of terminal value |
| Equity value | Enterprise value - Debt + Cash |
| Value per share | Equity value / Shares outstanding |
| ARR | Average accounting profit / Investment |

---

## Tech Stack

- Python
- Streamlit
- Pandas
- NumPy
- numpy-financial

---

## How to Run Locally

1. Clone this repository
2. Open the project folder in a terminal
3. Install the libraries: `pip install -r requirements.txt`
4. Start the app: `streamlit run main.py`

---

## Limitations

This is an educational tool. The DCF is simplified and does not adjust for items such as minority interest, leases or preferred stock. Results depend heavily on your assumptions, so use the sensitivity table to see how much they matter.

---

## Roadmap

- Auto-fetch debt, cash and shares from market data, so users only enter a ticker
- A companion stock comparison tool covering correlation, beta and volatility

---

## Author

Piyush Kalal, B.Com student and CMA (US) candidate.

LinkedIn: https://www.linkedin.com/in/piyush-kalal
