# Results Folder Guide

This folder contains all output files from the DRM liquidity analysis.

## Files Overview

### 1. **executive_summary.txt** ⭐ START HERE
**Purpose:** Quick overview for your report introduction/conclusion  
**Contents:**
- Research question and sample description
- Key finding (derivative effect on liquidity)
- Model quality metrics
- Methodology summary
- Limitations
- Final conclusion

**Use this for:** Executive summary, abstract, quick reference

---

### 2. **descriptive_statistics.txt** 📊 GROUP COMPARISONS
**Purpose:** Unadjusted differences between derivative users and non-users  
**Contents:**
- Overall sample statistics (all 58 firms)
- Comparison table: Users vs Non-Users
  - Mean values for each variable
  - Standard deviations
  - Statistical significance tests
- Key findings (raw differences)
- Important note about confounding

**Use this for:** 
- Descriptive statistics section
- Table 1 in your report
- Understanding raw differences BEFORE controlling for other factors

**Key insight:** Shows that derivative users have:
- More liquid stocks (lnILLIQ = -24.38 vs -19.44)  
- Larger firm size (FIRMSIZE = 24.84 vs 21.48)
- Higher trading volume

---

### 3. **regression_results_complete.txt** 📈 MAIN ANALYSIS
**Purpose:** Full regression analysis with all models  
**Contents:**

#### MODEL 1: Between OLS (PRIMARY SPECIFICATION)
- Cross-sectional regression on 58 firms
- Shows derivative effect AFTER controlling for other factors
- **Key coefficient: DERIVUSED_FIRM = -1.88*** (p=0.0001)**
- Interpretation and economic significance

#### MODEL 2: Fixed Effects
- Within-firm variation analysis
- Cannot estimate derivative effect (absorbed)
- Shows how control variables affect liquidity

#### MODEL 3: Random Effects (Robustness)
- Alternative panel specification
- Can estimate derivative effect
- Confirms main finding

#### MODEL 4: Pooled OLS (Robustness)
- Baseline comparison
- Confirms main finding

#### Model Comparison Table
- Side-by-side coefficients
- Shows consistency across specifications

#### Recommended Interpretation
- Which model to use as primary
- How to interpret robustness checks
- How to compare adjusted vs unadjusted effects

**Use this for:**
- Methodology and results sections
- Table 2: Regression results
- Robustness checks discussion

---

## How to Use These Files for Your Report

### Step 1: Introduction
Copy from **executive_summary.txt**:
- Research question
- Sample description

### Step 2: Data & Descriptive Statistics
From **descriptive_statistics.txt**:
- Sample characteristics
- Table 1: Comparison of derivative users vs non-users
- Discuss raw differences

### Step 3: Methodology
From **regression_results_complete.txt**:
- Explain Between OLS approach
- Why it's appropriate for time-invariant treatment
- Control variables included

### Step 4: Results
From **regression_results_complete.txt**:
- Table 2: Regression coefficients (Model 1 primary, Models 2-4 robustness)
- Report key finding: DERIVUSED_FIRM = -1.88***
- Discuss statistical significance (p<0.001)
- Report model fit (R² = 88.7%)

### Step 5: Discussion
Compare findings across files:
- **Unadjusted difference** (descriptive_statistics.txt): -4.95 points
- **Adjusted effect** (regression_results_complete.txt): -1.88 points
- Interpretation: About 38% of raw difference is due to derivative usage itself; the rest is due to confounding (size, volume, etc.)

### Step 6: Conclusion
From **executive_summary.txt**:
- Restate key finding
- Acknowledge limitations
- Implications

---

## Quick Reference: Key Numbers for Your Report

| Metric | Value | Where to Find |
|--------|-------|---------------|
| Sample size | 58 firms | All files |
| Derivative users | 24 firms | All files |
| Non-users | 34 firms | All files |
| Raw liquidity difference | -4.95 | descriptive_statistics.txt |
| **Controlled derivative effect** | **-1.88*** | regression_results_complete.txt |
| Statistical significance | p = 0.0001 | regression_results_complete.txt |
| Model R² | 88.7% | regression_results_complete.txt |
| Sample size adequacy | Marginal but acceptable | executive_summary.txt |

---

## Understanding the Difference: -4.95 vs -1.88

**Raw difference (-4.95):** Simple average comparison  
- Derivative users: lnILLIQ = -24.38
- Non-users: lnILLIQ = -19.44
- This includes ALL differences between the groups

**Controlled effect (-1.88):** After accounting for other factors  
- Isolates the effect of derivative usage itself
- Controls for firm size, leverage, turnover, returns, volatility
- This is the "pure" derivative effect

**What happened to the rest?**  
-4.95 - (-1.88) = -3.07 points explained by:
- Derivative users being larger firms
- Derivative users having higher trading volume
- Other correlated characteristics

**Which one to report?**  
Both! But emphasize the controlled effect (-1.88) as your main finding.

---

## Generated: November 10, 2025
