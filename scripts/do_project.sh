#!/bin/bash
# Complete DRM Project Pipeline
# Runs all analysis from scratch

echo "Step 1/5: Fetching daily stock data..."
python3 fetch_daily_data.py

echo ""
echo "Step 2/5: Fetching accounting data..."
python3 fetch_accounting_data.py

echo ""
echo "Step 3/5: Creating panel dataset..."
python3 analysis.py

echo ""
echo "Step 4/5: Creating firm-level averages for Between OLS..."
python3 between_ols_prep.py

echo ""
echo "Step 5/5: Running all regressions..."
python3 regression_analysis.py

echo ""
echo "========================================================================"
echo "COMPLETE! Check results/regression_results.txt for full output"
echo "========================================================================"