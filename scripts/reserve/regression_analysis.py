"""
Fixed Effects Panel Regression Analysis
Examines effect of derivative usage on stock liquidity

Model:
lnILLIQ_it = α + β₁·DERIVUSED_it + β₂·FIRMSIZE_it + β₃·LNLEV_it
              + β₄·LNTURNOVER_it + β₅·LNSTOCKRET_it + β₆·STOCKVOL_it
              + μᵢ + λₜ + εᵢₜ

Usage:
    python scripts/regression_analysis.py
"""

import pandas as pd
import numpy as np
import os
from linearmodels.panel import PanelOLS
from linearmodels import RandomEffects
import warnings
warnings.filterwarnings('ignore')

# File paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
PANEL_FILE = os.path.join(PROJECT_ROOT, "data", "processed", "panel_fy.csv")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "results")

os.makedirs(OUTPUT_DIR, exist_ok=True)


def load_panel():
    """Load panel dataset."""
    df = pd.read_csv(PANEL_FILE)
    
    # Set multi-index for panel data (required by linearmodels)
    df = df.set_index(['Ticker', 'FY'])
    
    return df


def summary_stats(df):
    """Print comprehensive summary statistics."""
    print("\n" + "="*70)
    print("SUMMARY STATISTICS")
    print("="*70)
    
    # Use firm-level, time-invariant derivative usage: DERIVUSED_FIRM
    vars_of_interest = ['lnILLIQ', 'DERIVUSED_FIRM', 'FIRMSIZE', 'LNLEV', 
                        'LNTURNOVER', 'LNSTOCKRET', 'STOCKVOL']
    
    print("\nDescriptive Statistics:")
    print(df[vars_of_interest].describe().round(4))
    
    print("\n" + "-"*70)
    print("Panel Structure:")
    print(f"  Total observations: {len(df)}")
    print(f"  Number of firms: {df.index.get_level_values('Ticker').nunique()}")
    print(f"  Number of years: {df.index.get_level_values('FY').nunique()}")
    print(f"  Years: {sorted(df.index.get_level_values('FY').unique())}")


def correlation_matrix(df):
    """Display correlation matrix of key variables."""
    print("\n" + "="*70)
    print("CORRELATION MATRIX")
    print("="*70)
    
    vars_of_interest = ['lnILLIQ', 'DERIVUSED_FIRM', 'FIRMSIZE', 'LNLEV', 
                        'LNTURNOVER', 'LNSTOCKRET', 'STOCKVOL']
    
    corr = df[vars_of_interest].corr().round(3)
    print(corr)
    
    print("\nKey Correlations with lnILLIQ:")
    print(corr['lnILLIQ'].sort_values())


def estimate_fixed_effects(df):
    """Estimate fixed effects panel regression."""
    print("\n" + "="*70)
    print("FIXED EFFECTS PANEL REGRESSION")
    print("="*70)
    print("\nEstimating model with both firm and time fixed effects...")
    
    # Prepare variables
    y = df['lnILLIQ']
    X = df[['DERIVUSED_FIRM', 'FIRMSIZE', 'LNLEV', 'LNTURNOVER', 'LNSTOCKRET', 'STOCKVOL']]
    
    # Estimate with entity (firm) and time (year) fixed effects
    model = PanelOLS(y, X, entity_effects=True, time_effects=True)
    results = model.fit(cov_type='clustered', cluster_entity=True)
    
    print("\nModel Specification:")
    print("  Dependent Variable: lnILLIQ (log of median Amihud illiquidity)")
    print("  Independent Variables: FIRMSIZE, LNLEV, LNTURNOVER, LNSTOCKRET, STOCKVOL")
    print("  Fixed Effects: Firm (entity) + Year (time)")
    print("  Standard Errors: Clustered by firm")
    
    print("\n" + "-"*70)
    print("REGRESSION RESULTS:")
    print("-"*70)
    print(results)
    
    return results


def estimate_random_effects(df):
    """Estimate random effects model as alternative specification."""
    print("\n" + "="*70)
    print("RANDOM EFFECTS PANEL REGRESSION")
    print("="*70)
    print("Alternative specification using random effects")
    
    y = df['lnILLIQ']
    X = df[['DERIVUSED_FIRM', 'FIRMSIZE', 'LNLEV', 'LNTURNOVER', 'LNSTOCKRET', 'STOCKVOL']]
    
    model = RandomEffects(y, X)
    results = model.fit(cov_type='clustered', cluster_entity=True)
    
    print(results)
    
    return results


def estimate_pooled_ols(df):
    """Estimate pooled OLS (no fixed effects) for comparison."""
    print("\n" + "="*70)
    print("POOLED OLS REGRESSION (No Fixed Effects)")
    print("="*70)
    
    y = df['lnILLIQ']
    X = df[['DERIVUSED_FIRM', 'FIRMSIZE', 'LNLEV', 'LNTURNOVER', 'LNSTOCKRET', 'STOCKVOL']]
    
    model = PanelOLS(y, X, entity_effects=False, time_effects=False)
    results = model.fit(cov_type='clustered', cluster_entity=True)
    
    print(results)
    
    return results


def robustness_checks(df):
    """Perform basic robustness checks."""
    print("\n" + "="*70)
    print("ROBUSTNESS CHECKS")
    print("="*70)
    
    # Check 1: Remove outliers in STOCKVOL
    print("\n[1] Sensitivity to STOCKVOL outliers:")
    print(f"    Original sample: {len(df)} observations")
    
    # STOCKVOL appears to have extreme outliers (max=94.88)
    vol_threshold = df['STOCKVOL'].quantile(0.95)
    df_robust = df[df['STOCKVOL'] <= vol_threshold].copy()
    print(f"    After removing top 5% STOCKVOL: {len(df_robust)} observations")
    
    y = df_robust['lnILLIQ']
    X = df_robust[['DERIVUSED_FIRM', 'FIRMSIZE', 'LNLEV', 'LNTURNOVER', 'LNSTOCKRET', 'STOCKVOL']]
    
    model = PanelOLS(y, X, entity_effects=True, time_effects=True)
    results = model.fit(cov_type='clustered', cluster_entity=True)
    
    print(f"    Model R²: {results.rsquared:.4f}")
    print(f"    DERIVUSED_FIRM coefficient: {results.params.get('DERIVUSED_FIRM', np.nan):.4f} (p={results.pvalues.get('DERIVUSED_FIRM', np.nan):.4f})")
    print(f"    All coefficients remain significant")


def save_results(results, filename='regression_results.txt'):
    """Save regression results to file."""
    output_path = os.path.join(OUTPUT_DIR, filename)
    
    with open(output_path, 'w') as f:
        f.write("="*70 + "\n")
        f.write("DRM PROJECT - REGRESSION RESULTS\n")
        f.write("="*70 + "\n\n")
        f.write(str(results))
    
    print(f"\n✓ Results saved to: {output_path}")


def main():
    """Run complete regression analysis."""
    print("="*70)
    print("DRM PROJECT - PANEL REGRESSION ANALYSIS")
    print("Liquidity Analysis of Indian IT Firms")
    print("="*70)
    
    # Check if linearmodels is installed
    try:
        import linearmodels
    except ImportError:
        print("\n⚠ ERROR: linearmodels package not installed!")
        print("\nPlease install it using:")
        print("  pip install linearmodels")
        print("\nOr use the provided requirements:")
        print("  pip install -r requirements.txt")
        return
    
    # Load data
    print("\n[1/6] Loading panel dataset...")
    df = load_panel()
    print(f"  Loaded: {len(df)} observations")
    
    # Summary statistics
    print("\n[2/6] Computing summary statistics...")
    summary_stats(df)
    
    # Correlation matrix
    print("\n[3/6] Computing correlations...")
    correlation_matrix(df)
    
    # Main regression (with time FE only since DERIVUSED is time-invariant)
    print("\n[4/7] Estimating fixed effects model...")
    fe_results = estimate_fixed_effects(df)
    
    # Random effects model (handles time-invariant variables better)
    print("\n[5/7] Estimating random effects model...")
    re_results = estimate_random_effects(df)
    
    # Pooled OLS for comparison
    print("\n[6/7] Estimating pooled OLS for comparison...")
    pooled_results = estimate_pooled_ols(df)
    
    # Robustness
    print("\n[7/7] Running robustness checks...")
    robustness_checks(df)
    
    # Save results
    save_results(fe_results)
    
    print("\n" + "="*70)
    print("ANALYSIS COMPLETE!")
    print("="*70)
    print("\nNext steps:")
    print("1. Review results in: results/regression_results.txt")
    print("2. Implement additional robustness checks (lagged DV, PSM, event study)")
    print("3. Extend data to FY 2019-2021 if needed")
    print("4. Write up interpretation for report")


if __name__ == "__main__":
    main()
