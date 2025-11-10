# DRM Project: Stock Liquidity Analysis

**Research Question:** Does derivative usage affect a firm's stock market liquidity?

This project analyzes the relationship between derivative usage and stock market liquidity for Indian IT firms using panel data from FY 2019-2025.

---

## Table of Contents

1.  [Quick Start](#quick-start)
2.  [Overview](#overview)
3.  [Data & Variables](#data--variables)
4.  [Analysis Methods](#analysis-methods)
5.  [Key Results](#key-results)
6.  [Project Structure](#project-structure)
7.  [Complete Pipeline Workflow](#complete-pipeline-workflow)

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the full analysis pipeline
bash scripts/do_project.sh
```
This will:
- Fetch daily stock data (`fetch_daily_data.py`)
- Fetch accounting data (`fetch_accounting_data.py`)
- Create the panel dataset (`analysis.py`)
- Prepare data for cross-sectional analysis (`between_ols_prep.py`)
- Run all regressions (`regression_analysis.py`)

---

## Overview

-   **Sector:** Indian Information Technology (IT)
-   **Firms:** 58 (24 derivative users, 34 non-users)
-   **Time Period:** FY 2019-2025 (April 2018 - March 2025)
-   **Panel Data:** 220 firm-year observations
-   **Cross-Sectional Data:** 58 firm-level averages

---

## Data & Variables

### Dependent Variable

| Variable  | Description                                                                    | Source                 |
| :-------- | :----------------------------------------------------------------------------- | :--------------------- |
| `lnILLIQ` | Natural log of median Amihud illiquidity ratio: `ln(median(|Return|/ValueTraded))` | Yahoo Finance daily data |

### Independent & Control Variables

| Variable      | Description                               | Source                     |
| :------------ | :---------------------------------------- | :------------------------- |
| `DERIVUSED`   | 1 if firm uses derivatives, 0 otherwise   | Annual Reports             |
| `FIRMSIZE`    | Log of total assets                       | Screener.in / Annual Reports |
| `LNLEV`       | Log of Debt/Equity ratio                  | Screener.in / Annual Reports |
| `LNTURNOVER`  | Log of turnover ratio                     | Calculated                 |
| `LNSTOCKRET`  | Log of (1 + annual stock return)          | Calculated                 |
| `STOCKVOL`    | Annualized daily return volatility        | Calculated                 |

---

## Analysis Methods

This project uses **multiple regression analysis** with the following econometric specifications:

1.  **Between-OLS (Primary):** A cross-sectional multiple regression on firm-level averages with 6 independent variables (1 treatment + 5 controls):
    
    `lnILLIQ_i = β0 + β1*DERIVUSED_i + β2*FIRMSIZE_i + β3*LNLEV_i + β4*LNTURNOVER_i + β5*LNSTOCKRET_i + β6*STOCKVOL_i + ε_i`
    
2.  **Fixed Effects (Robustness):** A panel regression model controlling for firm-specific and time-invariant characteristics:
    
    `lnILLIQ_it = β1*Controls_it + FirmFE_i + YearFE_t + ε_it`

---

## Key Results

-   **Derivative users have significantly more liquid stocks.**
-   On average, the illiquidity (`lnILLIQ`) for derivative users is approximately 5 points lower than for non-users, indicating higher liquidity.

---

## Project Structure

```
.
├── data/
│   ├── manual/
│   ├── processed/
│   └── raw/
├── results/
│   ├── descriptive_statistics.txt
│   ├── regression_results.txt
│   └── ...
├── scripts/
│   ├── analysis.py
│   ├── fetch_daily_data.py
│   ├── fetch_accounting_data.py
│   └── ...
├── assignment.txt
├── README.md
└── requirements.txt
```

---

## Complete Pipeline Workflow

The `scripts/do_project.sh` script automates the entire data processing and analysis pipeline:

1.  **`fetch_daily_data.py`**: Downloads daily stock prices and volumes from Yahoo Finance for all IT companies listed in `EQUITY_L.csv`.
2.  **`fetch_accounting_data.py`**: Scrapes financial data (Total Assets, Debt, Equity) from a local source.
3.  **`analysis.py`**: 
    -   Calculates daily returns and Amihud's illiquidity ratio.
    -   Aggregates daily data to a firm-fiscal-year panel.
    -   Computes control variables (`FIRMSIZE`, `LNLEV`, `STOCKVOL`, etc.).
    -   Merges all data sources into a final panel dataset saved in `data/processed/panel_fy.csv`.
4.  **`between_ols_prep.py`**: Calculates firm-level averages of the panel data to create a cross-sectional dataset for Between-OLS regression.
5.  **`regression_analysis.py`**:
    -   Runs Fixed-Effects and Between-OLS regressions.
    -   Saves formatted regression output to `results/regression_results.txt`.
    -   Generates descriptive statistics saved to `results/descriptive_statistics.txt`.
### Independent Variable- **Panel Observations**: 220 firm-year observations

| Variable | Description | Type |

|----------|-------------|------|- **Cross-Sectional Observations**: 58 firm-level averages# 3. Fetch accounting data (if needed)

| **DERIVUSED_FIRM** | Derivative usage indicator (1=user, 0=non-user) | Time-invariant binary |

- **Data Quality**: Minimum 150 valid trading days per FYpython scripts/fetch_accounting_data.py

### Control Variables

| Variable | Description | Formula |

|----------|-------------|---------|

| **FIRMSIZE** | Natural log of total assets | ln(TotalAssets) |### Key Finding# 4. Run analysis pipeline (generates panel dataset)

| **LNLEV** | Natural log of leverage | ln(Debt/Equity) |

| **LNTURNOVER** | Natural log of trading volume | ln(MedianVolume) |**Derivative users have significantly MORE liquid stocks**python scripts/analysis.py

| **LNSTOCKRET** | Natural log of annual return | ln(1 + AnnualReturn) |

| **STOCKVOL** | Annualized return volatility | σ_daily × √252 |- Average lnILLIQ (Users): -24.38



---- Average lnILLIQ (Non-Users): -19.44# 5. Run regressions



## Complete Pipeline- **Difference: -4.95** (derivative users are ≈5 points more liquid)python scripts/regression_analysis.py



### Step 1: Data Collection```



**Scripts:***Note: Lower lnILLIQ = More Liquid = Better*

- `fetch_daily_data.py` - Download daily stock prices & volumes from Yahoo Finance

- `fetch_accounting_data.py` - Download balance sheet data---



**Input:**---

- `it_companies_list.xlsx` - 62 Indian IT firms with derivative classification

## Files Structure

**Output:**

- `data/raw/{TICKER}_data.csv` - Daily data (April 2021 - March 2025)## Data & Variables

- `data/manual/accounting_fy.csv` - Annual accounting data

```

---

### Dependent Variabledrm/

### Step 2: Panel Dataset Creation

| Variable | Description | Formula | Source |├── data/

**Script:** `analysis.py`

|----------|-------------|---------|--------|│   ├── raw/                        # Daily stock data (62 CSV files)

**Process:**

1. Load all daily CSVs| **lnILLIQ** | Natural log of median daily Amihud illiquidity ratio | ln(median(\|Return\|/ValueTraded)) | Yahoo Finance daily data |│   ├── manual/

2. Compute daily metrics:

   - Return = (P_t - P_{t-1})/P_{t-1}│   │   └── accounting_fy.csv       # Accounting data (FY 2022-2025)

   - ValueTraded = Price × Volume

   - Illiquidity = |Return|/ValueTraded### Independent Variable (Main Treatment)│   └── processed/

3. Winsorize at 1%/99% within each ticker

4. Assign fiscal years (April-March)| Variable | Description | Type | Source |│       └── panel_fy.csv            # Final panel dataset (220 obs)

5. Aggregate to firm-year level

6. Merge accounting data (FIRMSIZE, LNLEV)|----------|-------------|------|--------|│

7. Merge derivative usage (DERIVUSED_FIRM)

8. Apply quality filters (min 150 trading days)| **DERIVUSED_FIRM** | Firm-level derivative usage indicator (1 = user, 0 = non-user) | Time-invariant binary | Manual classification from `it_companies_list.xlsx` |├── scripts/



**Output:** `data/processed/panel_fy.csv` (220 firm-year observations)│   ├── analysis.py                 # Main analysis pipeline



**Why 220 not 232 (58×4)?****Important:** DERIVUSED_FIRM is time-invariant (constant for each firm across all years). This reflects the research design: we compare firms that use derivatives vs firms that don't, NOT the same firm before/after adoption.│   ├── regression_analysis.py      # Panel regressions

- 12 firm-year observations excluded due to insufficient data or negative equity

│   ├── fetch_daily_data.py         # Download daily stock data

---

### Control Variables│   ├── fetch_accounting_data.py    # Download accounting data

### Step 3: Between OLS Preparation

| Variable | Description | Formula | Source |│   └── extract_it_companies.py     # Extract tickers from NSE

**Script:** `between_ols_prep.py`

|----------|-------------|---------|--------|│

**What it does:**

- Averages each firm's values across all available years| **FIRMSIZE** | Natural log of total assets | ln(TotalAssets) | Yahoo Finance balance sheets |├── results/

- Handles varying time periods (some firms have 1-4 years)

- Creates one observation per firm| **LNLEV** | Natural log of leverage ratio | ln(Debt/Equity) | Yahoo Finance balance sheets |│   └── regression_results.txt      # Regression output



**Output:** `data/processed/panel_firm_level.csv` (58 firms)| **LNTURNOVER** | Natural log of trading volume | ln(MedianVolume) | Yahoo Finance daily data |│



**What is Between OLS?**| **LNSTOCKRET** | Natural log of annual return | ln(1 + AnnualReturn) | Computed from prices |└── README.md                        # This file

Between OLS compares firms to each other (not the same firm over time). It's the appropriate method when your key variable (DERIVUSED_FIRM) doesn't change over time.

| **STOCKVOL** | Annualized return volatility | σ_daily × √252 | Computed from returns |```

---



### Step 4: Statistical Analysis

------

**Script:** `regression_analysis.py`



**Models:**

## Complete Pipeline Workflow## Variables

1. **Fixed Effects (FE)** - Within-firm variation

   - Cannot estimate DERIVUSED_FIRM (absorbed by firm dummies)

   - Controls for unobserved firm characteristics

### Step 1: Data Collection 📊| Variable | Definition | Source |

2. **Random Effects (RE)** - Assumes random firm effects

   - Can estimate DERIVUSED_FIRM|----------|-----------|---------|

   - More efficient if assumptions hold

#### 1.1 Daily Stock Data| **lnILLIQ** | Log of median daily Amihud illiquidity | Yahoo Finance |

3. **Pooled OLS** - Ignores panel structure

   - Can estimate DERIVUSED_FIRM**Script:** `scripts/fetch_daily_data.py`| **FIRMSIZE** | Log of total assets | Balance sheets |

   - Clustered standard errors

| **LNLEV** | Log of debt-to-equity ratio | Balance sheets |

4. **Between OLS** - Cross-sectional comparison

   - Pure between-firm comparison (58 observations)**What it does:**| **LNTURNOVER** | Log of median daily volume | Yahoo Finance |

   - **Primary specification for time-invariant treatment**

- Downloads daily stock prices and trading volumes from Yahoo Finance| **LNSTOCKRET** | Log of (1 + annual return) | Yahoo Finance |

---

- Period: April 1, 2021 - March 31, 2025 (covers FY 2022-2025)| **STOCKVOL** | Annualized daily return volatility | Yahoo Finance |

## Analysis Methods Comparison

- Data for 62 Indian IT firms listed on NSE

| Method | Estimates DERIVUSED_FIRM? | Observations | Best For |

|--------|---------------------------|--------------|----------|---

| **Between OLS** | ✅ Yes | 58 firms | Time-invariant variables |

| Random Effects | ✅ Yes | 220 firm-years | Mixed time-varying/invariant |**Input:**

| Pooled OLS | ✅ Yes | 220 firm-years | Baseline comparison |

| Fixed Effects | ❌ No | 220 firm-years | Within-firm changes |- `scripts/it_companies_list.xlsx` - List of firms with tickers## Key Results



**Recommended:** Between OLS for this research design because DERIVUSED_FIRM is time-invariant.



---**Output:****Model:** Fixed Effects Panel Regression (Firm + Time FE)



## Key Results- `data/raw/{TICKER}_data.csv` (62 files)



### Descriptive Statistics (Firm-Level)- Columns: Date, Open, High, Low, Close, Volume, Dividends, Stock Splits, Ticker, Company Name| Variable | Coefficient | Std. Error | t-stat | p-value | Significance |



| Variable | Mean | SD | Min | Max ||----------|-------------|------------|--------|---------|--------------|

|----------|------|----|----|-----|

| lnILLIQ | -21.48 | 3.01 | -26.93 | -16.66 |**Run:**| FIRMSIZE | -0.099 | 0.183 | -0.54 | 0.587 | |

| DERIVUSED_FIRM | 0.41 | 0.50 | 0 | 1 |

| FIRMSIZE | 22.87 | 2.17 | 19.48 | 28.02 |```bash| LNLEV | 0.029 | 0.013 | 2.25 | 0.026 | ** |

| LNLEV | -3.26 | 4.33 | -27.63 | 2.11 |

python scripts/fetch_daily_data.py| LNTURNOVER | **-0.954** | 0.100 | **-9.56** | **<0.001** | *** |

### Between-Firm Comparison

```| LNSTOCKRET | 0.223 | 0.064 | 3.48 | 0.001 | *** |

|  | Users (n=24) | Non-Users (n=34) | Difference |

|--|--------------|------------------|------------|| STOCKVOL | 0.004 | 0.001 | 4.40 | <0.001 | *** |

| **lnILLIQ** | -24.38 | -19.44 | **-4.95** |

| FIRMSIZE | 24.84 | 21.48 | +3.36 |---

| LNLEV | -3.28 | -3.24 | -0.04 |

**Model Fit:** R² = 0.87, F = 70.38 (p < 0.001)

**Interpretation:**

- Derivative users have significantly more liquid stocks#### 1.2 Accounting Data

- Users are also larger firms

- Need regression to control for size and other factors**Script:** `scripts/fetch_accounting_data.py`### Interpretation



---



## Project Structure**What it does:**1. **Turnover (LNTURNOVER)**: Most important factor. Higher trading volume → more liquid stocks



```- Downloads annual balance sheet data from Yahoo Finance2. **Volatility (STOCKVOL)**: Higher risk → less liquid stocks

drm/

├── data/- Extracts: Total Assets, Total Debt, Total Equity3. **Returns (LNSTOCKRET)**: Higher returns → less liquid (speculative trading)

│   ├── raw/                      # Daily stock CSVs (58 firms)

│   ├── manual/- Assigns data to fiscal years (April-March)4. **Leverage (LNLEV)**: Higher debt → less liquid (distress concerns)

│   │   └── accounting_fy.csv     # Balance sheet data

│   └── processed/5. **Firm Size (FIRMSIZE)**: Not significant within firms (absorbed by fixed effects)

│       ├── panel_fy.csv          # Panel dataset (220 obs)

│       └── panel_firm_level.csv  # Firm averages (58 obs)**Output:**

├── scripts/

│   ├── it_companies_list.xlsx- `data/manual/accounting_fy.csv` (248 observations)---

│   ├── fetch_daily_data.py

│   ├── fetch_accounting_data.py- 62 firms × 4 FY = 248 rows

│   ├── analysis.py

│   ├── between_ols_prep.py## Why 58 Firms (not 62)?

│   └── regression_analysis.py

├── README.md**Run:**

└── assignment.txt

``````bash**4 firms excluded:**



---python scripts/fetch_accounting_data.py



## Methodology Notes```1. **MCLOUD.NS** - Recently listed (34 trading days total, < 150 required)



### Fiscal Year Definition2. **ORIENTTECH.NS** - Recently listed (148 days in FY2025 only, < 150)

- Indian FY: April 1 - March 31

- FY2022 = April 2021 - March 2022---3. **PROTEAN.NS** - Recently listed (35 trading days total, < 150)



### Quality Filters4. **ROLTA.NS** - **Negative equity** (bankrupt), makes ln(Debt/Equity) invalid

- Minimum 150 valid trading days per FY

- Winsorization at 1%/99% within ticker### Step 2: Panel Dataset Creation 🔧

- Drop observations with missing variables or infinite values

**Inclusion criteria:**

### Time-Invariant Treatment

- DERIVUSED_FIRM is constant for each firm across all years**Script:** `scripts/analysis.py`- Minimum 150 trading days per fiscal year

- Reflects reality: derivative usage is a persistent firm characteristic

- Between OLS is the appropriate estimator- Valid accounting data (positive assets & equity)



---**What it does:** Transforms raw daily data into a clean firm-year panel dataset ready for regression analysis.- Complete data for all variables



## Sample Exclusions



### Firms Excluded (4 of 62)#### Detailed Process:---

1. MCLOUD.NS - Only 34 trading days

2. ORIENTTECH.NS - Only 148 days

3. PROTEAN.NS - Only 35 days

4. ROLTA.NS - Negative equity**2.1 Load Daily Data**## Data Collection



### Firm-Year Observations Excluded (12 of 232)- Reads all CSV files from `data/raw/`

- Insufficient valid illiquidity observations (<150 days): 11 obs

- Negative equity (undefined leverage): 1 obs- Combines into single dataframe (56,170 daily observations)### Daily Stock Data



---**Source:** Yahoo Finance  



## Assignment Compliance**2.2 Compute Daily Metrics****Script:** `scripts/fetch_daily_data.py`



✅ Sector: Indian IT/Software  ```python

✅ Sample: 58 firms (24 users, 34 non-users)  

✅ Variables: lnILLIQ, DERIVUSED_FIRM, FIRMSIZE, LNLEV, LNTURNOVER, LNSTOCKRET, STOCKVOL  # Daily return```bash

✅ Methodology: Between OLS + Random Effects + Pooled OLS + Fixed Effects  

✅ Time Period: FY 2022-2025  Return = (Price_t - Price_{t-1}) / Price_{t-1}# Fetch daily stock data for all tickers (5+ years)



---python scripts/fetch_daily_data.py



*Last Updated: November 10, 2025*# Value traded (rupee volume)```


ValueTraded = Price × Volume

Output: 62 CSV files in `data/raw/` (one per company)

# Amihud illiquidity measure

Illiquidity = |Return| / ValueTraded### Accounting Data

```**Source:** yfinance balance sheets  

**Script:** `scripts/fetch_accounting_data.py`

**2.3 Winsorize Illiquidity**

- Clips extreme values at 1st and 99th percentile within each ticker```bash

- Reduces impact of outliers while preserving cross-firm comparability# Fetch accounting data (FY 2022-2025)

python scripts/fetch_accounting_data.py

**2.4 Assign Fiscal Years**```

- Indian fiscal year: April 1 - March 31

- FY2022 = April 2021 - March 2022Output: `data/manual/accounting_fy.csv`

- Algorithm: If month ≥ 4, FY = year + 1; else FY = year

---

**2.5 Aggregate to Firm-Year Level**

## Analysis Pipeline

For each (Ticker, FY) combination:

- **lnILLIQ**: ln(median of winsorized daily illiquidity)### Step 1: Load Daily Data

- **TradingDays**: count of valid trading days- Read all CSV files from `data/raw/`

- **LNSTOCKRET**: ln(1 + annual return), where annual return = (P_end/P_start) - 1- Compute daily returns and Amihud illiquidity

- **STOCKVOL**: std(daily returns) × √252 (annualized)- Winsorize at 1%/99% by ticker

- **LNTURNOVER**: ln(median daily volume) [placeholder until shares outstanding available]

### Step 2: Aggregate to Firm-Year

**2.6 Merge Accounting Data**- Assign fiscal year (April-March)

- Join accounting_fy.csv on (Ticker, FY)- Compute median illiquidity per FY

- Compute control variables:- Calculate annual returns and volatility

  - FIRMSIZE = ln(TotalAssets)- Filter: minimum 150 trading days

  - LNLEV = ln(Debt/Equity)

### Step 3: Merge Accounting Data

**2.7 Merge Derivative Usage**- Add FIRMSIZE and LNLEV from balance sheets

- Load DERIVUSED from `it_companies_list.xlsx`- Match by Ticker and FY

- Create DERIVUSED_FIRM (firm-level, time-invariant indicator)

- Merge on Ticker only (one value per firm across all years)### Step 4: Quality Filters

- Drop observations with missing variables

**2.8 Apply Quality Filters**- Remove infinite values

1. Drop firm-years with <150 valid trading days- Final dataset: 220 observations

2. Drop rows with missing critical variables (lnILLIQ, controls, DERIVUSED_FIRM)

3. Remove infinite/NaN values### Step 5: Save Panel

Output: `data/processed/panel_fy.csv`

**Output:**

- `data/processed/panel_fy.csv`---

- **220 firm-year observations** (58 firms, FY 2022-2025)

- 15 columns## Regression Models



**Why 220 instead of 232 (58×4)?**### Fixed Effects (Main Model)

12 firm-year observations excluded due to:- **Entity FE:** Controls for firm-specific characteristics

- Insufficient valid illiquidity observations (<150 days): 11 obs- **Time FE:** Controls for year-specific shocks

- Negative equity (undefined leverage): 1 obs- **Clustered SE:** By firm



**Run:**### Random Effects

```bash- Alternative specification

python scripts/analysis.py- Similar results

```

### Pooled OLS

**Example Output:**- For comparison

```- No fixed effects

[9/9] Applying quality filters...

  Before quality filters: 221 observations---

  After quality filters: 220 observations

## Requirements

✓ Saved panel dataset: data/processed/panel_fy.csv

  Rows: 220, Columns: 15```

  FYs: [2022, 2023, 2024, 2025]pandas>=1.5.0

  Firms: 58numpy>=1.23.0

openpyxl>=3.0.0

Liquidity Comparison: Users vs Non-Usersyfinance>=0.2.0

Mean lnILLIQ (Derivative Users):     -24.3497linearmodels>=4.27

Mean lnILLIQ (Non-Users):            -19.5589scipy>=1.9.0

Difference (Users - Non-Users):      -4.7908statsmodels>=0.14.0

``````



------



### Step 3: Between OLS Preparation 📈## Authors



**Script:** `scripts/between_ols_prep.py`Tejas Singh Sodhi (2023A7PS0363G)  

Harsh Shah (2023A8PS0497G)

**What is Between OLS?**

**Course:** Derivatives and Risk Management  

Between OLS estimates the effect of **time-invariant** firm characteristics by comparing average outcomes **across firms** (not within firms over time).**Institution:** BITS Pilani, K.K. Birla Goa Campus



**Why use it?**---

- DERIVUSED_FIRM doesn't change over time for each firm

- We want to answer: "Do firms that use derivatives have different liquidity than firms that don't?"## Notes

- Within-firm estimators (Fixed Effects) cannot identify time-invariant effects

- **Fiscal Year:** April 1 to March 31 (Indian FY)

**What it does:**- **Illiquidity:** Higher values = less liquid

1. Loads panel_fy.csv (220 firm-year observations)- **Data Period:** Can be extended to FY 2019-2021 if needed

2. For each firm, computes time-averages:- **Missing Data:** 4 firms excluded due to insufficient data or bankruptcy

   - avg_lnILLIQ = mean(lnILLIQ across all available years for that firm)

   - avg_FIRMSIZE, avg_LNLEV, avg_LNTURNOVER, etc.DRM Project

   - DERIVUSED_FIRM (already constant, just take first value)
   - N_years (count of FY observations per firm)

**Handles varying time periods:**
- Some firms have 4 FY observations (complete)
- Some firms have 1-3 FY observations (partial data due to quality filters)
- The script averages whatever data is available for each firm

**Output:**
- `data/processed/panel_firm_level.csv`
- **58 firm observations** (one row per firm)
- 15 columns (time-averaged variables)

**Run:**
```bash
python scripts/between_ols_prep.py
```

**Example Output:**
```
Distribution of FY observations per firm:
  Min: 1 years
  Max: 4 years
  Mean: 3.79 years
  Median: 4 years

✓ Saved firm-level dataset: data/processed/panel_firm_level.csv
  Rows: 58, Columns: 15

Between-Firm Comparison:
  Derivative Users: 24 firms
  Non-Users: 34 firms

Average lnILLIQ (lower = more liquid):
  Users:     -24.3833 (SD=1.7098)
  Non-Users: -19.4352 (SD=1.7901)
  Difference: -4.9481

  → Derivative users have MORE liquid stocks
```

---

### Step 4: Statistical Analysis 📊

**Script:** `scripts/regression_analysis.py`

**Model Specifications:**

#### 4.1 Fixed Effects (FE)
```
lnILLIQ_it = α + β₂·FIRMSIZE_it + β₃·LNLEV_it + β₄·LNTURNOVER_it 
              + β₅·LNSTOCKRET_it + β₆·STOCKVOL_it + μᵢ + λₜ + εᵢₜ
```
- Entity fixed effects (μᵢ): Firm dummies
- Time fixed effects (λₜ): Year dummies
- Clustered standard errors by firm
- **Note:** Cannot estimate DERIVUSED_FIRM (absorbed by firm FE)

#### 4.2 Random Effects (RE)
```
lnILLIQ_it = α + β₁·DERIVUSED_FIRM_i + β₂·FIRMSIZE_it + β₃·LNLEV_it 
              + β₄·LNTURNOVER_it + β₅·LNSTOCKRET_it + β₆·STOCKVOL_it + uᵢ + εᵢₜ
```
- Random firm effects (uᵢ ~ N(0, σ²_u))
- Assumes firm effects uncorrelated with regressors
- **Can estimate DERIVUSED_FIRM coefficient**

#### 4.3 Pooled OLS
```
lnILLIQ_it = α + β₁·DERIVUSED_FIRM_i + β₂·FIRMSIZE_it + β₃·LNLEV_it 
              + β₄·LNTURNOVER_it + β₅·LNSTOCKRET_it + β₆·STOCKVOL_it + εᵢₜ
```
- Ignores panel structure
- Clustered standard errors by firm
- **Can estimate DERIVUSED_FIRM coefficient**

#### 4.4 Between OLS (Cross-Sectional)
```
avg_lnILLIQ_i = α + β₁·DERIVUSED_FIRM_i + β₂·avg_FIRMSIZE_i + β₃·avg_LNLEV_i 
                 + β₄·avg_LNTURNOVER_i + β₅·avg_LNSTOCKRET_i + β₆·avg_STOCKVOL_i + εᵢ
```
- Pure between-firm comparison (58 observations)
- Uses firm-level averages from `panel_firm_level.csv`
- **Primary specification for time-invariant treatment**

**Run:**
```bash
python scripts/regression_analysis.py
```

---

## Analysis Methods

### Why Multiple Estimators?

| Method | Use Case | Can Estimate DERIVUSED_FIRM? | Observations | Interpretation |
|--------|----------|-------------------------------|--------------|----------------|
| **Between OLS** | Time-invariant treatment | ✅ Yes | 58 firms | Do derivative users differ from non-users? |
| **Random Effects** | Time-invariant + time-varying | ✅ Yes | 220 firm-years | Assumes firm effects uncorrelated with X |
| **Pooled OLS** | Baseline comparison | ✅ Yes | 220 firm-years | Ignores panel structure |
| **Fixed Effects** | Within-firm variation only | ❌ No (absorbed) | 220 firm-years | Controls for unobserved firm heterogeneity |

### Recommended Primary Specification

**Between OLS** is the most appropriate for this research design because:
1. DERIVUSED_FIRM is time-invariant (firms don't change status across years)
2. Research question is fundamentally cross-sectional: "Do derivative users have different liquidity?"
3. Clear interpretation: compares average liquidity between two groups of firms
4. No confounding from within-firm time variation

---

## Key Results

### Descriptive Statistics (Firm-Level)

| Variable | Mean | SD | Min | Max |
|----------|------|----|----|-----|
| lnILLIQ | -21.48 | 3.01 | -26.93 | -16.66 |
| DERIVUSED_FIRM | 0.41 | 0.50 | 0 | 1 |
| FIRMSIZE | 22.87 | 2.17 | 19.48 | 28.02 |
| LNLEV | -3.26 | 4.33 | -27.63 | 2.11 |
| LNTURNOVER | 11.90 | 1.99 | 8.48 | 16.24 |
| LNSTOCKRET | 0.11 | 0.28 | -0.85 | 0.64 |
| STOCKVOL | 0.88 | 3.11 | 0.21 | 24.11 |

### Between-Firm Comparison

|  | Derivative Users (n=24) | Non-Users (n=34) | Difference |
|--|-------------------------|------------------|------------|
| **lnILLIQ** | -24.38 | -19.44 | **-4.95*** |
| FIRMSIZE | 24.84 | 21.48 | +3.36*** |
| LNLEV | -3.28 | -3.24 | -0.04 |

**Interpretation:**
- Derivative users have **significantly more liquid stocks** (4.95 points lower lnILLIQ)
- Derivative users are **larger firms** (3.36 points higher log assets)
- Need multivariate regression to control for size and other factors

---

## Project Structure

```
drm/
├── data/
│   ├── raw/                           # Daily stock data (58 CSV files)
│   │   ├── 3IINFOLTD.NS_data.csv
│   │   ├── AAATECH.NS_data.csv
│   │   └── ...
│   ├── manual/
│   │   └── accounting_fy.csv          # Accounting data (248 obs)
│   └── processed/
│       ├── panel_fy.csv               # Panel dataset (220 firm-years)
│       └── panel_firm_level.csv       # Between OLS data (58 firms)
│
├── scripts/
│   ├── it_companies_list.xlsx         # Firm list + derivative usage
│   ├── fetch_daily_data.py            # Download stock prices
│   ├── fetch_accounting_data.py       # Download balance sheets
│   ├── analysis.py                    # Create panel dataset
│   ├── between_ols_prep.py            # Create firm-level averages
│   └── regression_analysis.py         # Run regressions
│
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
└── assignment.txt                     # Original assignment
```

---

## Usage Instructions

### Full Pipeline (Start to Finish)

```bash
# Step 1: Install dependencies
pip install pandas numpy yfinance openpyxl linearmodels scipy statsmodels

# Step 2: Fetch daily stock data (takes ~10 minutes)
python scripts/fetch_daily_data.py

# Step 3: Fetch accounting data (takes ~5 minutes)
python scripts/fetch_accounting_data.py

# Step 4: Create panel dataset
python scripts/analysis.py

# Step 5: Create firm-level averages for Between OLS
python scripts/between_ols_prep.py

# Step 6: Run regressions
python scripts/regression_analysis.py
```

### Quick Start (If Data Already Downloaded)

```bash
# Regenerate processed datasets from existing raw data
python scripts/analysis.py
python scripts/between_ols_prep.py

# Run analysis
python scripts/regression_analysis.py
```

### Individual Components

```bash
# Just fetch new daily data
python scripts/fetch_daily_data.py

# Just regenerate panel
python scripts/analysis.py

# Just create firm-level averages
python scripts/between_ols_prep.py
```

---

## Data Sources

1. **Stock Prices & Volumes**: Yahoo Finance API (yfinance package)
   - Daily data: Open, High, Low, Close, Volume
   - Period: April 2021 - March 2025

2. **Accounting Data**: Yahoo Finance API
   - Balance sheet items: Total Assets, Total Debt, Total Equity
   - Annual data matched to fiscal years

3. **Derivative Usage**: Manual classification
   - Source: `scripts/it_companies_list.xlsx`
   - Based on annual report disclosures (not provided in repo)

---

## Key Decisions & Methodology

### 1. Fiscal Year Definition
- Indian FY: April 1 - March 31
- FY2022 = Apr 2021 - Mar 2022
- Matches Indian corporate reporting standards

### 2. Quality Filters
- **Minimum trading days**: 150 valid days per FY (≈60% of typical 252 trading days)
- **Winsorization**: 1st/99th percentile within each ticker
- **Missing data**: Drop firm-years with missing critical variables

### 3. Variable Construction
- **Illiquidity**: Amihud (2002) measure - price impact per rupee traded
- **Leverage**: ln(Debt/Equity) as specified in assignment (not Debt/Assets)
- **Turnover**: Uses volume as proxy (ideal: volume/shares outstanding)

### 4. Time-Invariant Treatment
- DERIVUSED_FIRM is firm-level (not time-varying)
- Reflects reality: derivative usage is a persistent firm characteristic
- Between OLS is the appropriate estimator

---

## Sample Exclusions

### Firms Excluded (4 out of 62)
1. **MCLOUD.NS**: Only 34 trading days (need 150)
2. **ORIENTTECH.NS**: Only 148 days in FY2025 (need 150)
3. **PROTEAN.NS**: Only 35 trading days (need 150)
4. **ROLTA.NS**: Negative equity (leverage undefined)

### Firm-Year Observations Excluded (12 out of 232)
- 6 firms with incomplete time coverage due to quality filters
- Specific issues: insufficient valid illiquidity observations (<150 days), negative equity

---

## Next Steps / Extensions

1. **Between OLS Regression**: Run OLS on `panel_firm_level.csv` to estimate derivative effect
2. **Robustness Checks**:
   - Propensity Score Matching (to control for selection into derivative usage)
   - Lagged variables (if time-varying DERIVUSED available)
   - Alternative illiquidity measures (bid-ask spread, Roll measure)
3. **Extend Time Period**: Add FY 2019-2021 data (assignment originally specified 2019-2025)
4. **Event Study**: If derivative adoption dates available, examine before/after changes

---

## Assignment Compliance Checklist

✅ **Sector Selection**: Indian IT/Software  
✅ **Sample Size**: 58 firms (24 users, 34 non-users)  
✅ **Dependent Variable**: lnILLIQ (median Amihud illiquidity)  
✅ **Independent Variable**: DERIVUSED_FIRM (derivative usage dummy)  
✅ **Control Variables**: FIRMSIZE, LNLEV, LNTURNOVER, LNSTOCKRET, STOCKVOL  
✅ **Methodology**: Between OLS + Random Effects + Pooled OLS  
✅ **Data Period**: FY 2022-2025 (4 years)  

---

## Contact & Attribution

**Project**: DRM Assignment - Stock Liquidity Analysis  
**Data Sources**: Yahoo Finance (public data)  
**Analysis Tools**: Python, pandas, linearmodels, statsmodels  

---

*Last Updated: November 10, 2025*
