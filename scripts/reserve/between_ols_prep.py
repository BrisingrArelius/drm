"""
Between OLS Data Preparation
Collapses panel data to firm-level averages for cross-sectional analysis.

Between OLS estimates the effect of time-invariant firm characteristics
by comparing average outcomes across firms (not within firms over time).

Usage:
    python scripts/between_ols_prep.py
"""

import pandas as pd
import numpy as np
import os

# File paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
PANEL_FILE = os.path.join(PROJECT_ROOT, "data", "processed", "panel_fy.csv")
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "data", "processed", "panel_firm_level.csv")


def collapse_to_firm_level(df):
    """
    Collapse panel data to firm-level averages.
    
    For each firm, compute:
    - Mean of all continuous variables across available FYs
    - DERIVUSED_FIRM (already time-invariant, just take first value)
    - N_years: count of FY observations per firm
    
    Args:
        df: Panel dataframe with columns [Ticker, FY, lnILLIQ, DERIVUSED_FIRM, ...]
    
    Returns:
        DataFrame with one row per firm
    """
    # Variables to average
    continuous_vars = ['lnILLIQ', 'FIRMSIZE', 'LNLEV', 'LNTURNOVER', 
                       'LNSTOCKRET', 'STOCKVOL', 'TradingDays', 
                       'MedianILLIQ', 'MedianVolume']
    
    # Time-invariant variable (take first value)
    time_invariant = ['DERIVUSED_FIRM']
    
    # Optional accounting variables (if present)
    accounting_vars = ['TotalAssets', 'TotalDebt', 'TotalEquity']
    
    # Build aggregation dictionary
    agg_dict = {}
    
    # Average continuous variables
    for var in continuous_vars:
        if var in df.columns:
            agg_dict[var] = 'mean'
    
    # Take first value of time-invariant variables
    for var in time_invariant:
        if var in df.columns:
            agg_dict[var] = 'first'
    
    # Average accounting variables if present
    for var in accounting_vars:
        if var in df.columns:
            agg_dict[var] = 'mean'
    
    # Count number of years per firm
    agg_dict['FY'] = 'count'
    
    # Perform aggregation
    firm_level = df.groupby('Ticker').agg(agg_dict).reset_index()
    
    # Rename FY count column
    firm_level = firm_level.rename(columns={'FY': 'N_years'})
    
    return firm_level


def main():
    """Run the between OLS data preparation."""
    print("="*70)
    print("Between OLS Data Preparation")
    print("="*70)
    
    # Load panel data
    print("\n[1/3] Loading panel dataset...")
    if not os.path.exists(PANEL_FILE):
        print(f"ERROR: Panel file not found: {PANEL_FILE}")
        print("Please run scripts/analysis.py first to generate the panel.")
        return
    
    df = pd.read_csv(PANEL_FILE)
    print(f"  Loaded: {len(df)} firm-year observations")
    print(f"  Firms: {df['Ticker'].nunique()}")
    print(f"  Years: {sorted(df['FY'].unique())}")
    
    # Show distribution of observations per firm
    obs_per_firm = df.groupby('Ticker').size()
    print(f"\n  Distribution of FY observations per firm:")
    print(f"    Min: {obs_per_firm.min()} years")
    print(f"    Max: {obs_per_firm.max()} years")
    print(f"    Mean: {obs_per_firm.mean():.2f} years")
    print(f"    Median: {obs_per_firm.median():.0f} years")
    
    # Collapse to firm level
    print("\n[2/3] Collapsing to firm-level averages...")
    firm_df = collapse_to_firm_level(df)
    print(f"  Created: {len(firm_df)} firm-level observations")
    print(f"  Variables: {list(firm_df.columns)}")
    
    # Summary statistics
    print("\n[3/3] Summary statistics for firm-level data...")
    summary_vars = ['lnILLIQ', 'DERIVUSED_FIRM', 'FIRMSIZE', 'LNLEV', 
                    'LNTURNOVER', 'LNSTOCKRET', 'STOCKVOL', 'N_years']
    available_vars = [v for v in summary_vars if v in firm_df.columns]
    print(firm_df[available_vars].describe().round(4))
    
    # Save output
    firm_df.to_csv(OUTPUT_FILE, index=False)
    print(f"\n✓ Saved firm-level dataset: {OUTPUT_FILE}")
    print(f"  Rows: {len(firm_df)}, Columns: {len(firm_df.columns)}")
    
    # Between-firm comparison
    if 'DERIVUSED_FIRM' in firm_df.columns:
        print("\n" + "="*70)
        print("Between-Firm Comparison: Derivative Users vs Non-Users")
        print("="*70)
        
        users = firm_df[firm_df['DERIVUSED_FIRM'] == 1]
        non_users = firm_df[firm_df['DERIVUSED_FIRM'] == 0]
        
        print(f"\nNumber of firms:")
        print(f"  Derivative Users: {len(users)}")
        print(f"  Non-Users: {len(non_users)}")
        
        if 'lnILLIQ' in firm_df.columns:
            print(f"\nAverage lnILLIQ (lower = more liquid):")
            print(f"  Users:     {users['lnILLIQ'].mean():.4f} (SD={users['lnILLIQ'].std():.4f})")
            print(f"  Non-Users: {non_users['lnILLIQ'].mean():.4f} (SD={non_users['lnILLIQ'].std():.4f})")
            print(f"  Difference: {users['lnILLIQ'].mean() - non_users['lnILLIQ'].mean():.4f}")
            print(f"\n  → Derivative users have {'MORE' if users['lnILLIQ'].mean() < non_users['lnILLIQ'].mean() else 'LESS'} liquid stocks")
        
        if 'FIRMSIZE' in firm_df.columns:
            print(f"\nAverage FIRMSIZE:")
            print(f"  Users:     {users['FIRMSIZE'].mean():.4f}")
            print(f"  Non-Users: {non_users['FIRMSIZE'].mean():.4f}")
            print(f"  Difference: {users['FIRMSIZE'].mean() - non_users['FIRMSIZE'].mean():.4f}")
    
    print("\n" + "="*70)
    print("COMPLETE!")
    print("="*70)
    print("\nNext step: Run Between OLS regression using panel_firm_level.csv")
    print("This estimates the effect of derivative usage by comparing firms")
    print("(not by comparing the same firm over time)")


if __name__ == "__main__":
    main()
