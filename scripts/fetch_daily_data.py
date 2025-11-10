"""
Fetch daily stock data for IT companies from Yahoo Finance.
Downloads Adjusted Close, Volume, and other daily metrics.

Usage:
    python scripts/fetch_daily_data.py
"""

import pandas as pd
import yfinance as yf
import os
from datetime import datetime, timedelta

# Constants
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
RAW_DIR = os.path.join(PROJECT_ROOT, "data", "raw")
IT_COMPANIES_FILE = os.path.join(SCRIPT_DIR, "it_companies_list.xlsx")

# Date range - FY 2022 to FY 2025 (April 2021 to March 2025)
START_DATE = "2021-04-01"  # FY 2022 starts
END_DATE = "2025-03-31"    # FY 2025 ends

# Ensure output directory exists
os.makedirs(RAW_DIR, exist_ok=True)


def fetch_ticker_data(ticker, company_name):
    """
    Fetch historical data for a single ticker.
    Returns True if successful, False otherwise.
    """
    try:
        print(f"Fetching {ticker} ({company_name})...", end=" ")
        
        # Download data
        stock = yf.Ticker(ticker)
        df = stock.history(start=START_DATE, end=END_DATE)
        
        if df.empty:
            print("❌ No data")
            return False
        
        # Reset index to make Date a column
        df = df.reset_index()
        
        # Add ticker and company name
        df['Ticker'] = ticker
        df['Company Name'] = company_name
        
        # Reorder columns to match existing format
        # Note: yfinance returns 'Close' (already adjusted), 'Dividends', 'Stock Splits'
        cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 
                'Dividends', 'Stock Splits', 'Ticker', 'Company Name']
        df = df[cols]
        
        # Save to CSV
        output_file = os.path.join(RAW_DIR, f"{ticker}_data.csv")
        df.to_csv(output_file, index=False)
        
        print(f"✓ {len(df)} days")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Fetch data for all IT companies."""
    print("="*70)
    print("DAILY STOCK DATA FETCHER")
    print("="*70)
    print(f"Date Range: {START_DATE} to {END_DATE} (FY 2022-2025)")
    print(f"Output Directory: {RAW_DIR}")
    print("="*70)
    
    # Load ticker list
    print("\n[1/2] Loading ticker list...")
    df_tickers = pd.read_excel(IT_COMPANIES_FILE)
    
    # Get ticker and company name columns
    if 'Ticker' in df_tickers.columns and 'Company Name' in df_tickers.columns:
        ticker_col = 'Ticker'
        company_col = 'Company Name'
    else:
        # Assume first column is company name and second is ticker
        company_col = df_tickers.columns[0]
        ticker_col = df_tickers.columns[1]
    
    print(f"  Found {len(df_tickers)} companies")
    
    # Fetch data for each ticker
    print(f"\n[2/2] Fetching data for {len(df_tickers)} tickers...")
    print("-"*70)
    
    success_count = 0
    fail_count = 0
    
    for i, row in df_tickers.iterrows():
        ticker = row[ticker_col]
        company_name = row[company_col] if pd.notna(row[company_col]) else ticker
        
        if pd.isna(ticker):
            continue
        
        print(f"[{i+1}/{len(df_tickers)}] ", end="")
        if fetch_ticker_data(ticker, company_name):
            success_count += 1
        else:
            fail_count += 1
    
    # Summary
    print("\n" + "="*70)
    print("FETCH COMPLETE")
    print("="*70)
    print(f"✓ Success: {success_count} tickers")
    print(f"✗ Failed:  {fail_count} tickers")
    print(f"\nData saved to: {RAW_DIR}")
    print("\nNext step: Run analysis.py to process the data")
    print("  python scripts/analysis.py")


if __name__ == "__main__":
    main()
