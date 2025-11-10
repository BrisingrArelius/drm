"""
Analysis pipeline for DRM project.
Computes firm-year liquidity metrics and prepares panel dataset.

Usage:
    python scripts/analysis.py
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

# Constants
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
RAW_DIR = os.path.join(PROJECT_ROOT, "data", "raw")
PROCESSED_DIR = os.path.join(PROJECT_ROOT, "data", "processed")
IT_COMPANIES_FILE = os.path.join(SCRIPT_DIR, "it_companies_list.xlsx")

EPS = 1e-12  # Small epsilon to avoid log(0)
TRADING_DAYS_YEAR = 252
MIN_TRADING_DAYS = 150  # Minimum 150 days per FY to be included

# Ensure output directory exists
os.makedirs(PROCESSED_DIR, exist_ok=True)


def assign_fiscal_year(date_series):
    """
    Convert dates to Indian fiscal year (April-March).
    FY2021 = Apr 2020 - Mar 2021
    
    Returns integer FY ending year.
    """
    dates = pd.to_datetime(date_series)
    fy = dates.dt.year
    # If month >= 4 (Apr-Dec), FY is next calendar year
    # If month <= 3 (Jan-Mar), FY is current calendar year
    fy = np.where(dates.dt.month >= 4, dates.dt.year + 1, dates.dt.year)
    return fy


def winsorize_series(series, lower=0.01, upper=0.99):
    """Winsorize a series at specified percentiles."""
    lower_bound = series.quantile(lower)
    upper_bound = series.quantile(upper)
    return series.clip(lower_bound, upper_bound)


def load_all_daily_data():
    """
    Load all daily CSVs from data/raw directory.
    Returns combined DataFrame with columns: Date, Ticker, Company Name, Adj Close, Volume, etc.
    """
    all_data = []
    
    for filename in os.listdir(RAW_DIR):
        if not filename.endswith('_data.csv'):
            continue
            
        filepath = os.path.join(RAW_DIR, filename)
        try:
            df = pd.read_csv(filepath)
            
            # Normalize column names
            df.columns = df.columns.str.strip()
            
            # Ensure we have required columns
            required = ['Date', 'Ticker', 'Volume']
            if not all(col in df.columns for col in required):
                print(f"WARN: {filename} missing required columns, skipping")
                continue
            
            # Find price column (prefer Adj Close, fallback to Close)
            if 'Adj Close' in df.columns:
                df['Price'] = df['Adj Close']
            elif 'Close' in df.columns:
                df['Price'] = df['Close']
            else:
                print(f"WARN: {filename} has no price column, skipping")
                continue
            
            all_data.append(df)
            
        except Exception as e:
            print(f"ERROR loading {filename}: {e}")
            continue
    
    if not all_data:
        raise ValueError("No daily data files found in data/raw/")
    
    combined = pd.concat(all_data, ignore_index=True)
    combined['Date'] = pd.to_datetime(combined['Date'])
    
    return combined


def compute_daily_metrics(df):
    """
    Compute daily returns and illiquidity components.
    
    Adds columns:
    - Return: daily % return
    - ValueTraded: Price * Volume (INR traded)
    - Illiquidity: |Return| / ValueTraded (per INR price impact)
    """
    df = df.copy()
    df = df.sort_values(['Ticker', 'Date'])
    
    # Compute returns by ticker
    df['Return'] = df.groupby('Ticker')['Price'].pct_change()
    
    # Value traded (rupee volume)
    df['ValueTraded'] = df['Price'] * df['Volume']
    
    # Illiquidity: |Return| / ValueTraded
    # Only compute where ValueTraded > 0 and Return is not NaN
    valid_mask = (df['ValueTraded'] > 0) & (~df['Return'].isna())
    df['Illiquidity'] = np.nan
    df.loc[valid_mask, 'Illiquidity'] = np.abs(df.loc[valid_mask, 'Return']) / df.loc[valid_mask, 'ValueTraded']
    
    return df


def winsorize_illiquidity_by_ticker(df):
    """
    Winsorize Illiquidity at 1st/99th percentile within each ticker.
    This preserves cross-firm comparability.
    """
    df = df.copy()
    df['Illiquidity_W'] = df.groupby('Ticker')['Illiquidity'].transform(
        lambda x: winsorize_series(x, 0.01, 0.99)
    )
    return df


def aggregate_to_fy(df):
    """
    Aggregate daily data to firm-year level.
    
    Computes:
    - lnILLIQ: log(median daily winsorized illiquidity + epsilon)
    - MedianILLIQ: raw median (for robustness)
    - TradingDays: count of valid trading days
    - LNSTOCKRET: ln(1 + annual simple return)
    - STOCKVOL: annualized daily return volatility
    - LNTURNOVER: log(median daily turnover ratio)
    """
    df = df.copy()
    
    # Assign fiscal year
    df['FY'] = assign_fiscal_year(df['Date'])
    
    # Group by Ticker and FY
    grouped = df.groupby(['Ticker', 'FY'])
    
    # Aggregate metrics
    agg_data = []
    
    for (ticker, fy), group in grouped:
        # Sort by date within group
        group = group.sort_values('Date')
        
        # Filter valid illiquidity observations
        valid_illiq = group.dropna(subset=['Illiquidity_W'])
        
        if len(valid_illiq) < MIN_TRADING_DAYS:
            # Skip FY with insufficient data
            continue
        
        # Compute metrics
        median_illiq = valid_illiq['Illiquidity_W'].median()
        trading_days = len(valid_illiq)
        
        # Annual return: (P_end / P_start) - 1
        prices = group.dropna(subset=['Price'])
        if len(prices) >= 2:
            p_start = prices.iloc[0]['Price']
            p_end = prices.iloc[-1]['Price']
            annual_return = (p_end / p_start) - 1
        else:
            annual_return = np.nan
        
        # Volatility: std of daily returns
        returns = group.dropna(subset=['Return'])
        if len(returns) >= 2:
            vol_daily = returns['Return'].std()
            vol_annual = vol_daily * np.sqrt(TRADING_DAYS_YEAR)
        else:
            vol_annual = np.nan
        
        # Turnover: median daily turnover ratio (Volume as proxy since no shares outstanding yet)
        # For now, use median daily volume as placeholder
        # Better: median(Volume / SharesOutstanding) when accounting data available
        median_volume = group['Volume'].median()
        
        agg_data.append({
            'Ticker': ticker,
            'FY': fy,
            'TradingDays': trading_days,
            'MedianILLIQ': median_illiq,
            'lnILLIQ': np.log(median_illiq + EPS),
            'LNSTOCKRET': np.log(1 + annual_return) if not np.isnan(annual_return) else np.nan,
            'STOCKVOL': vol_annual,
            'MedianVolume': median_volume,
            'LNTURNOVER': np.log(median_volume + EPS)  # Placeholder; improve with shares outstanding
        })
    
    return pd.DataFrame(agg_data)


def load_derivused():
    """
    Load DERIVUSED from it_companies_list.xlsx.
    Assumes last column contains 0 or 1.
    Returns DataFrame with Ticker and DERIVUSED.
    """
    df = pd.read_excel(IT_COMPANIES_FILE)
    
    # Get ticker column
    if 'Ticker' in df.columns:
        ticker_col = 'Ticker'
    else:
        # Assume second column is ticker
        ticker_col = df.columns[1]
    
    # Get last column as DERIVUSED
    derivused_col = df.columns[-1]
    
    result = df[[ticker_col, derivused_col]].copy()
    result.columns = ['Ticker', 'DERIVUSED']
    
    # Ensure DERIVUSED is 0 or 1
    result['DERIVUSED'] = result['DERIVUSED'].fillna(0).astype(int)
    
    return result


def merge_panel(liquidity_df, accounting_df=None):
    """
    Merge liquidity metrics with accounting data.
    Accounting data varies by FY (merge on Ticker and FY).
    """
    panel = liquidity_df.copy()
    
    # Merge accounting data if provided
    if accounting_df is not None and not accounting_df.empty:
        panel = panel.merge(accounting_df, on=['Ticker', 'FY'], how='left')
    
    return panel


def apply_quality_filters(df):
    """
    Apply data quality filters:
    - TradingDays >= 150 (already enforced in aggregation)
    - Drop rows with missing key variables
    """
    df = df.copy()
    
    # Drop rows with missing critical variables (all required for analysis)
    required_vars = ['lnILLIQ', 'FIRMSIZE', 'LNLEV', 
                     'LNTURNOVER', 'LNSTOCKRET', 'STOCKVOL']
    
    print(f"  Before quality filters: {len(df)} observations")
    
    # Drop infinite values first
    df = df.replace([np.inf, -np.inf], np.nan)
    
    # Drop rows with missing required variables
    df = df.dropna(subset=required_vars)
    
    print(f"  After quality filters: {len(df)} observations")
    
    return df


def save_panel(df, filename='panel_fy.csv'):
    """Save panel dataset to processed directory."""
    output_path = os.path.join(PROCESSED_DIR, filename)
    df.to_csv(output_path, index=False)
    print(f"\n✓ Saved panel dataset: {output_path}")
    print(f"  Rows: {len(df)}, Columns: {len(df.columns)}")
    print(f"  FYs: {sorted(df['FY'].unique())}")
    print(f"  Firms: {df['Ticker'].nunique()}")


# ============================================================================
# OPTIONAL: Accounting data functions (not called in main by default)
# ============================================================================

def load_accounting_data(filepath=None):
    """
    Load accounting data from CSV.
    Expected columns: Ticker, FY, TotalAssets, Debt, Equity, SharesOutstanding
    
    Not called in main() by default.
    """
    if filepath is None:
        filepath = os.path.join(PROJECT_ROOT, "data", "manual", "accounting_fy.csv")
    
    if not os.path.exists(filepath):
        print(f"WARN: Accounting data not found at {filepath}")
        return pd.DataFrame()
    
    df = pd.read_csv(filepath)
    return df


def compute_control_variables(accounting_df):
    """
    Compute control variables from accounting data:
    - FIRMSIZE = ln(TotalAssets)
    - LNLEV = ln(Debt/Equity) as specified in assignment
    
    Returns DataFrame with: Ticker, FY, FIRMSIZE, LNLEV
    """
    df = accounting_df.copy()
    
    # FIRMSIZE = ln(TotalAssets)
    df['FIRMSIZE'] = np.log(df['TotalAssets'].replace(0, np.nan))
    
    # LNLEV = ln(Debt/Equity) as per assignment specification
    # Add small epsilon to handle zero debt cases
    df['DebtToEquity'] = df['TotalDebt'] / df['TotalEquity'].replace(0, np.nan)
    df['LNLEV'] = np.log(df['DebtToEquity'].replace(0, EPS))
    
    # Select relevant columns
    result = df[['Ticker', 'FY', 'FIRMSIZE', 'LNLEV', 'TotalAssets', 'TotalDebt', 'TotalEquity']].copy()
    
    return result


# ============================================================================
# Main pipeline
# ============================================================================

def main():
    """Run the full analysis pipeline."""
    print("="*70)
    print("DRM Project - Analysis Pipeline")
    print("="*70)
    
    print("\n[1/9] Loading daily data from data/raw/...")
    daily_df = load_all_daily_data()
    print(f"  Loaded {len(daily_df):,} daily observations for {daily_df['Ticker'].nunique()} tickers")
    
    print("\n[2/9] Computing daily returns and illiquidity...")
    daily_df = compute_daily_metrics(daily_df)
    
    print("\n[3/9] Winsorizing illiquidity by ticker (1%/99%)...")
    daily_df = winsorize_illiquidity_by_ticker(daily_df)
    
    print("\n[4/7] Aggregating to firm-year level...")
    fy_df = aggregate_to_fy(daily_df)
    print(f"  Created {len(fy_df)} firm-year observations")
    
    print("\n[5/7] Loading accounting data...")
    accounting_df = load_accounting_data()
    if accounting_df.empty:
        print("  ⚠ WARNING: No accounting data found!")
        print("  FIRMSIZE and LNLEV will be missing.")
        accounting_controls = None
    else:
        print(f"  Loaded {len(accounting_df)} accounting observations")
        print(f"  FYs available: {sorted(accounting_df['FY'].unique())}")
        
        print("\n[6/7] Computing control variables (FIRMSIZE, LNLEV)...")
        accounting_controls = compute_control_variables(accounting_df)
        print(f"  Computed controls for {accounting_controls['Ticker'].nunique()} firms")
    
    print("\n[7/7] Merging panel dataset...")
    panel_df = merge_panel(fy_df, accounting_controls)
    print(f"  Panel size: {len(panel_df)} firm-year observations")
    
    print("\n[8/7] Applying quality filters...")
    panel_df = apply_quality_filters(panel_df)
    
    print("\n" + "="*70)
    print("Pipeline complete!")
    print("="*70)
    
    # Save output
    save_panel(panel_df)
    
    # Summary statistics
    print("\n" + "="*70)
    print("Summary Statistics - All Analysis Variables")
    print("="*70)
    summary_vars = ['lnILLIQ', 'FIRMSIZE', 'LNLEV', 
                    'LNTURNOVER', 'LNSTOCKRET', 'STOCKVOL']
    print(panel_df[summary_vars].describe().round(4))
    
    # Check by fiscal year
    print("\n" + "="*70)
    print("Observations by Fiscal Year")
    print("="*70)
    print(panel_df['FY'].value_counts().sort_index())
    
    return panel_df


if __name__ == "__main__":
    panel = main()
