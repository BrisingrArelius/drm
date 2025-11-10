import pandas as pd
import yfinance as yf
import time
import os

# Load NSE Equity List
equity_file = "EQUITY_L.csv"  # Replace with your file path
df = pd.read_csv(equity_file)

# Map Symbols to Yahoo Finance Tickers
df['Yahoo_Ticker'] = df['SYMBOL'] + ".NS"

# Fetch Sector/Industry Data from Yahoo Finance
output_file = 'it_companies_list.xlsx'
columns = ['Company Name', 'Ticker', 'Sector', 'Industry', 'Market Cap']

# Initialize the Excel file if it doesn't exist
if not os.path.exists(output_file):
    pd.DataFrame(columns=columns).to_excel(output_file, index=False)

try:
    for ticker in df['Yahoo_Ticker']:
        try:
            stock = yf.Ticker(ticker)
            info = stock.info

            sector = info.get('sector', 'Unknown')
            industry = info.get('industry', 'Unknown')

            # Filter for Technology sector or IT-related industries
            if sector == 'Technology' or 'Software' in industry or 'IT' in industry:
                company_data = {
                    'Company Name': info.get('longName', ticker.replace('.NS', '')),
                    'Ticker': ticker,
                    'Sector': sector,
                    'Industry': industry,
                    'Market Cap': info.get('marketCap', 0)
                }

                # Append to Excel file
                existing_df = pd.read_excel(output_file)
                updated_df = pd.concat([existing_df, pd.DataFrame([company_data])], ignore_index=True)
                updated_df = updated_df.sort_values('Market Cap', ascending=False)
                updated_df.to_excel(output_file, index=False)

                print(f"✓ Saved IT company: {ticker} - {industry}")

            time.sleep(0.1)  # Be nice to Yahoo's servers

        except Exception as e:
            print(f"✗ Error fetching {ticker}: {e}")
            continue

except KeyboardInterrupt:
    print("\nKeyboardInterrupt detected. Progress saved.")

print(f"\nAll progress saved to '{output_file}'")