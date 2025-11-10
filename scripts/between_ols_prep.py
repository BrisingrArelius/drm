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
    
    # Save descriptive statistics to results folder
    results_dir = os.path.join(PROJECT_ROOT, "results")
    os.makedirs(results_dir, exist_ok=True)
    
    output_file = os.path.join(results_dir, "descriptive_statistics.txt")
    
    with open(output_file, 'w') as f:
        f.write("="*70 + "\n")
        f.write("DESCRIPTIVE STATISTICS - BETWEEN-FIRM ANALYSIS\n")
        f.write("="*70 + "\n\n")
        
        f.write("Data: Firm-level averages (FY 2022-2025)\n")
        f.write(f"Sample: {len(firm_df)} firms\n")
        f.write(f"  - Derivative Users: {firm_df['DERIVUSED_FIRM'].sum()}\n")
        f.write(f"  - Non-Users: {(firm_df['DERIVUSED_FIRM'] == 0).sum()}\n\n")
        
        f.write("="*70 + "\n")
        f.write("OVERALL SAMPLE STATISTICS\n")
        f.write("="*70 + "\n\n")
        
        desc = firm_df[available_vars].describe()
        f.write(desc.to_string() + "\n\n")
        
        f.write("="*70 + "\n")
        f.write("COMPARISON: DERIVATIVE USERS vs NON-USERS\n")
        f.write("="*70 + "\n\n")
        
        users = firm_df[firm_df['DERIVUSED_FIRM'] == 1]
        non_users = firm_df[firm_df['DERIVUSED_FIRM'] == 0]
        
        # Detailed comparison table
        f.write(f"{'Variable':<15} {'Users (n=24)':<20} {'Non-Users (n=34)':<20} {'Difference':<15} {'Sig.':<10}\n")
        f.write("-"*80 + "\n")
        
        from scipy import stats as sp_stats
        
        for var in ['lnILLIQ', 'FIRMSIZE', 'LNLEV', 'LNTURNOVER', 'LNSTOCKRET', 'STOCKVOL']:
            if var in firm_df.columns:
                user_mean = users[var].mean()
                non_user_mean = non_users[var].mean()
                diff = user_mean - non_user_mean
                
                # T-test
                t_stat, p_val = sp_stats.ttest_ind(users[var], non_users[var])
                sig = '***' if p_val < 0.001 else '**' if p_val < 0.01 else '*' if p_val < 0.05 else ''
                
                f.write(f"{var:<15} {user_mean:>8.4f} (SD={users[var].std():.2f})  ")
                f.write(f"{non_user_mean:>8.4f} (SD={non_users[var].std():.2f})  ")
                f.write(f"{diff:>10.4f}     {sig:<10}\n")
        
        f.write("\nSignificance: *** p<0.001, ** p<0.01, * p<0.05\n\n")
        
        f.write("="*70 + "\n")
        f.write("KEY FINDINGS (Unadjusted Differences)\n")
        f.write("="*70 + "\n\n")
        
        lnilliq_diff = users['lnILLIQ'].mean() - non_users['lnILLIQ'].mean()
        firmsize_diff = users['FIRMSIZE'].mean() - non_users['FIRMSIZE'].mean()
        
        f.write("1. LIQUIDITY DIFFERENCE:\n")
        f.write(f"   Derivative users: lnILLIQ = {users['lnILLIQ'].mean():.4f}\n")
        f.write(f"   Non-users:        lnILLIQ = {non_users['lnILLIQ'].mean():.4f}\n")
        f.write(f"   Difference:               = {lnilliq_diff:.4f}\n\n")
        
        if lnilliq_diff < 0:
            f.write("   → Derivative users have MORE LIQUID stocks\n")
            f.write("     (Lower lnILLIQ = More Liquid)\n\n")
        else:
            f.write("   → Derivative users have LESS LIQUID stocks\n\n")
        
        f.write("2. FIRM SIZE DIFFERENCE:\n")
        f.write(f"   Derivative users: FIRMSIZE = {users['FIRMSIZE'].mean():.4f}\n")
        f.write(f"   Non-users:        FIRMSIZE = {non_users['FIRMSIZE'].mean():.4f}\n")
        f.write(f"   Difference:                = {firmsize_diff:.4f}\n\n")
        
        if firmsize_diff > 0:
            f.write("   → Derivative users are LARGER firms\n\n")
        else:
            f.write("   → Derivative users are SMALLER firms\n\n")
        
        f.write("3. IMPORTANT NOTE:\n")
        f.write("   These are UNADJUSTED differences (simple group averages).\n")
        f.write("   They do NOT control for confounding factors.\n\n")
        f.write("   Example: The liquidity difference could be due to:\n")
        f.write("   - Direct effect of derivative usage\n")
        f.write("   - Indirect effect through firm size\n")
        f.write("   - Other correlated characteristics\n\n")
        f.write("   → See regression_results.txt for ADJUSTED effects\n")
        f.write("     (controlling for size, leverage, turnover, etc.)\n\n")
        
        f.write("="*70 + "\n")
        f.write("END OF DESCRIPTIVE STATISTICS\n")
        f.write("="*70 + "\n")
    
    print(f"\n✓ Descriptive statistics saved to: {output_file}")
    
    print("\n" + "="*70)
    print("COMPLETE!")
    print("="*70)
    print("\nNext step: Run regression_analysis.py for controlled effects")


if __name__ == "__main__":
    main()
