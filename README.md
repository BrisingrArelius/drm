# DRM Project: Stock Liquidity Analysis
**Indian IT/Software Firms (FY 2022-2025)**

Analysis of stock market liquidity determinants for Indian IT companies.

---

## Overview

**Research Question:** What factors determine stock market liquidity for Indian IT firms?

**Dataset:** 220 firm-year observations (58 firms × 4 years)  
**Period:** FY 2022-2025  
**Sector:** Indian IT/Software companies

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Fetch daily stock data (if needed)
python scripts/fetch_daily_data.py

# 3. Fetch accounting data (if needed)
python scripts/fetch_accounting_data.py

# 4. Run analysis pipeline (generates panel dataset)
python scripts/analysis.py

# 5. Run regressions
python scripts/regression_analysis.py
```

---

## Files Structure

```
drm/
├── data/
│   ├── raw/                        # Daily stock data (62 CSV files)
│   ├── manual/
│   │   └── accounting_fy.csv       # Accounting data (FY 2022-2025)
│   └── processed/
│       └── panel_fy.csv            # Final panel dataset (220 obs)
│
├── scripts/
│   ├── analysis.py                 # Main analysis pipeline
│   ├── regression_analysis.py      # Panel regressions
│   ├── fetch_daily_data.py         # Download daily stock data
│   ├── fetch_accounting_data.py    # Download accounting data
│   └── extract_it_companies.py     # Extract tickers from NSE
│
├── results/
│   └── regression_results.txt      # Regression output
│
└── README.md                        # This file
```

---

## Variables

| Variable | Definition | Source |
|----------|-----------|---------|
| **lnILLIQ** | Log of median daily Amihud illiquidity | Yahoo Finance |
| **FIRMSIZE** | Log of total assets | Balance sheets |
| **LNLEV** | Log of debt-to-equity ratio | Balance sheets |
| **LNTURNOVER** | Log of median daily volume | Yahoo Finance |
| **LNSTOCKRET** | Log of (1 + annual return) | Yahoo Finance |
| **STOCKVOL** | Annualized daily return volatility | Yahoo Finance |

---

## Key Results

**Model:** Fixed Effects Panel Regression (Firm + Time FE)

| Variable | Coefficient | Std. Error | t-stat | p-value | Significance |
|----------|-------------|------------|--------|---------|--------------|
| FIRMSIZE | -0.099 | 0.183 | -0.54 | 0.587 | |
| LNLEV | 0.029 | 0.013 | 2.25 | 0.026 | ** |
| LNTURNOVER | **-0.954** | 0.100 | **-9.56** | **<0.001** | *** |
| LNSTOCKRET | 0.223 | 0.064 | 3.48 | 0.001 | *** |
| STOCKVOL | 0.004 | 0.001 | 4.40 | <0.001 | *** |

**Model Fit:** R² = 0.87, F = 70.38 (p < 0.001)

### Interpretation

1. **Turnover (LNTURNOVER)**: Most important factor. Higher trading volume → more liquid stocks
2. **Volatility (STOCKVOL)**: Higher risk → less liquid stocks
3. **Returns (LNSTOCKRET)**: Higher returns → less liquid (speculative trading)
4. **Leverage (LNLEV)**: Higher debt → less liquid (distress concerns)
5. **Firm Size (FIRMSIZE)**: Not significant within firms (absorbed by fixed effects)

---

## Why 58 Firms (not 62)?

**4 firms excluded:**

1. **MCLOUD.NS** - Recently listed (34 trading days total, < 150 required)
2. **ORIENTTECH.NS** - Recently listed (148 days in FY2025 only, < 150)
3. **PROTEAN.NS** - Recently listed (35 trading days total, < 150)
4. **ROLTA.NS** - **Negative equity** (bankrupt), makes ln(Debt/Equity) invalid

**Inclusion criteria:**
- Minimum 150 trading days per fiscal year
- Valid accounting data (positive assets & equity)
- Complete data for all variables

---

## Data Collection

### Daily Stock Data
**Source:** Yahoo Finance  
**Script:** `scripts/fetch_daily_data.py`

```bash
# Fetch daily stock data for all tickers (5+ years)
python scripts/fetch_daily_data.py
```

Output: 62 CSV files in `data/raw/` (one per company)

### Accounting Data
**Source:** yfinance balance sheets  
**Script:** `scripts/fetch_accounting_data.py`

```bash
# Fetch accounting data (FY 2022-2025)
python scripts/fetch_accounting_data.py
```

Output: `data/manual/accounting_fy.csv`

---

## Analysis Pipeline

### Step 1: Load Daily Data
- Read all CSV files from `data/raw/`
- Compute daily returns and Amihud illiquidity
- Winsorize at 1%/99% by ticker

### Step 2: Aggregate to Firm-Year
- Assign fiscal year (April-March)
- Compute median illiquidity per FY
- Calculate annual returns and volatility
- Filter: minimum 150 trading days

### Step 3: Merge Accounting Data
- Add FIRMSIZE and LNLEV from balance sheets
- Match by Ticker and FY

### Step 4: Quality Filters
- Drop observations with missing variables
- Remove infinite values
- Final dataset: 220 observations

### Step 5: Save Panel
Output: `data/processed/panel_fy.csv`

---

## Regression Models

### Fixed Effects (Main Model)
- **Entity FE:** Controls for firm-specific characteristics
- **Time FE:** Controls for year-specific shocks
- **Clustered SE:** By firm

### Random Effects
- Alternative specification
- Similar results

### Pooled OLS
- For comparison
- No fixed effects

---

## Requirements

```
pandas>=1.5.0
numpy>=1.23.0
openpyxl>=3.0.0
yfinance>=0.2.0
linearmodels>=4.27
scipy>=1.9.0
statsmodels>=0.14.0
```

---

## Authors

Tejas Singh Sodhi (2023A7PS0363G)  
Harsh Shah (2023A8PS0497G)

**Course:** Derivatives and Risk Management  
**Institution:** BITS Pilani, K.K. Birla Goa Campus

---

## Notes

- **Fiscal Year:** April 1 to March 31 (Indian FY)
- **Illiquidity:** Higher values = less liquid
- **Data Period:** Can be extended to FY 2019-2021 if needed
- **Missing Data:** 4 firms excluded due to insufficient data or bankruptcy

DRM Project
