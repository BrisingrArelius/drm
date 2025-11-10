"""
Fetch accounting data for IT companies using yfinance.
Extracts Total Assets, Total Debt, Total Equity for FIRMSIZE and leverage calculations.

Usage:
    python scripts/fetch_accounting_data.py
"""

import pandas as pd
import yfinance as yf
import os
from datetime import datetime
import time

# Constants
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "data", "manual", "accounting_fy.csv")
IT_COMPANIES_FILE = os.path.join(SCRIPT_DIR, "it_companies_list.xlsx")

# Ensure output directory exists
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

# Fiscal year to calendar year mapping for Indian FY
FY_TO_YEAR = {
    2022: 2022,  # FY2022 ends March 31, 2022
    2023: 2023,  # FY2023 ends March 31, 2023
    2024: 2024,  # FY2024 ends March 31, 2024
    2025: 2025   # FY2025 ends March 31, 2025
}


def fetch_accounting_for_ticker(ticker, company_name, fy_list):
    """
    Fetch accounting data for a single ticker across fiscal years.
    
    Returns DataFrame with columns: Ticker, CompanyName, FY, TotalAssets, TotalDebt, TotalEquity
    """
    print(f"\nFetching accounting data for {ticker} ({company_name})...")
    
    results = []
    
    try:
        stock = yf.Ticker(ticker)
        
        # Get balance sheet (annual)
        balance_sheet = stock.balance_sheet
        
        if balance_sheet is None or balance_sheet.empty:
            print(f"  ⚠ No balance sheet data available for {ticker}")
            return pd.DataFrame()
        
        # Balance sheet columns are dates (most recent first)
        dates = balance_sheet.columns
        
        print(f"  Available dates: {[d.strftime('%Y-%m-%d') for d in dates[:5]]}")
        
        for fy in fy_list:
            # For Indian FY ending March 31, look for data from that calendar year
            target_year = FY_TO_YEAR[fy]
            
            # Find the closest date to March 31 of target year
            target_date = pd.Timestamp(f"{target_year}-03-31")
            
            # Find date within +/- 3 months
            matching_dates = [d for d in dates 
                            if abs((d - target_date).days) <= 90]
            
            if not matching_dates:
                print(f"  ⚠ No data for FY{fy} (looking for ~{target_date.strftime('%Y-%m-%d')})")
                continue
            
            # Use the closest date
            closest_date = min(matching_dates, key=lambda d: abs((d - target_date).days))
            
            # Extract financial metrics
            bs_col = balance_sheet[closest_date]
            
            # Total Assets
            total_assets = None
            for key in ['Total Assets', 'TotalAssets']:
                if key in bs_col.index:
                    total_assets = bs_col[key]
                    break
            
            # Total Debt (try multiple keys)
            total_debt = None
            for key in ['Total Debt', 'TotalDebt', 'Long Term Debt', 'Short Long Term Debt']:
                if key in bs_col.index:
                    total_debt = bs_col[key]
                    break
            
            # If can't find total debt, sum components
            if total_debt is None or pd.isna(total_debt):
                long_term = bs_col.get('Long Term Debt', 0)
                short_term = bs_col.get('Current Debt', 0)
                if pd.notna(long_term) and pd.notna(short_term):
                    total_debt = long_term + short_term
            
            # Total Equity
            total_equity = None
            for key in ['Total Stockholder Equity', 'Stockholders Equity', 'Total Equity Gross Minority Interest']:
                if key in bs_col.index:
                    total_equity = bs_col[key]
                    break
            
            # Shares Outstanding
            shares_outstanding = None
            for key in ['Share Issued', 'Ordinary Shares Number', 'Common Stock Shares Outstanding']:
                if key in bs_col.index:
                    shares_outstanding = bs_col[key]
                    break
            
            # If not in balance sheet, try to get from stock info
            if shares_outstanding is None or pd.isna(shares_outstanding):
                try:
                    shares_outstanding = stock.info.get('sharesOutstanding', None)
                except:
                    pass
            
            results.append({
                'Ticker': ticker,
                'CompanyName': company_name,
                'FY': fy,
                'Date': closest_date.strftime('%Y-%m-%d'),
                'TotalAssets': total_assets,
                'TotalDebt': total_debt if pd.notna(total_debt) else 0,
                'TotalEquity': total_equity,
                'SharesOutstanding': shares_outstanding
            })
            
            # Format values for display
            assets_str = f"{total_assets:.2e}" if pd.notna(total_assets) else "N/A"
            debt_str = f"{total_debt:.2e}" if pd.notna(total_debt) else "0"
            equity_str = f"{total_equity:.2e}" if pd.notna(total_equity) else "N/A"
            shares_str = f"{shares_outstanding:.2e}" if pd.notna(shares_outstanding) else "N/A"
            
            print(f"  ✓ FY{fy}: Assets={assets_str}, Debt={debt_str}, Equity={equity_str}, Shares={shares_str}")
        
    except Exception as e:
        print(f"  ✗ Error fetching data for {ticker}: {e}")
    
    return pd.DataFrame(results)


def main():
    """Fetch accounting data for all IT companies."""
    print("="*70)
    print("ACCOUNTING DATA FETCHER")
    print("="*70)
    
    # Load ticker list
    print("\n[1/3] Loading ticker list...")
    df_tickers = pd.read_excel(IT_COMPANIES_FILE)
    
    # Get ticker and company name columns
    if 'Ticker' in df_tickers.columns and 'Company Name' in df_tickers.columns:
        ticker_col = 'Ticker'
        company_col = 'Company Name'
    else:
        # Assume first column is company name and second is ticker
        ticker_col = df_tickers.columns[1]
        company_col = df_tickers.columns[0]
    
    print(f"  Found {len(df_tickers)} tickers")
    
    # Fiscal years to fetch
    fy_list = [2022, 2023, 2024, 2025]
    
    # Fetch data for each ticker
    print(f"\n[2/3] Fetching accounting data for FY{min(fy_list)}-FY{max(fy_list)}...")
    all_data = []
    
    for i, row in df_tickers.iterrows():
        ticker = row[ticker_col]
        company_name = row[company_col] if pd.notna(row[company_col]) else ticker
        
        if pd.isna(ticker):
            continue
            
        print(f"\n[{i+1}/{len(df_tickers)}] {ticker}")
        data = fetch_accounting_for_ticker(ticker, company_name, fy_list)
        if not data.empty:
            all_data.append(data)
        
        # Rate limiting to avoid being blocked
        # if i % 10 == 0:
        #     print("\n  ⏸ Pausing for 5 seconds to avoid rate limiting...")
        #     time.sleep(5)
        # else:
        #     time.sleep(0.5)
    
    # Combine and save
    print(f"\n[3/3] Saving results...")
    
    if all_data:
        combined = pd.concat(all_data, ignore_index=True)
        combined.to_csv(OUTPUT_FILE, index=False)
        print(f"\n✓ Saved accounting data: {OUTPUT_FILE}")
        print(f"  Total observations: {len(combined)}")
        print(f"  Firms with data: {combined['Ticker'].nunique()}")
        print(f"\nSummary:")
        print(combined.groupby('FY').size())
        
        # Check completeness
        print("\n" + "="*70)
        print("DATA QUALITY CHECK")
        print("="*70)
        
        print("\nMissing Values:")
        missing = combined[['TotalAssets', 'TotalDebt', 'TotalEquity', 'SharesOutstanding']].isnull().sum()
        print(missing)
        
        print("\nFirms with complete data:")
        complete = combined.dropna(subset=['TotalAssets', 'TotalEquity'])
        print(f"  {complete['Ticker'].nunique()} firms have complete assets & equity data")
        complete_shares = combined.dropna(subset=['SharesOutstanding'])
        print(f"  {complete_shares['Ticker'].nunique()} firms have shares outstanding data")
        
    else:
        print("✗ No data fetched successfully")
    
    print("\n" + "="*70)
    print("COMPLETE")
    print("="*70)
    print("\nNext steps:")
    print("1. Review the data in: data/manual/accounting_fy.csv")
    print("2. For missing values, manually collect from:")
    print("   - Company annual reports")
    print("   - Screener.in")
    print("   - MoneyControl.com")
    print("3. Run: python scripts/merge_accounting_data.py")


if __name__ == "__main__":
    main()
