import os
import time
import traceback
from datetime import datetime, timedelta
from edgar import set_identity, Company

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRICES_DIR = os.path.join(BASE_DIR, "data", "prices")
FILINGS_DIR = os.path.join(BASE_DIR, "data", "filings")

def get_tickers():
    if not os.path.exists(PRICES_DIR):
        print(f"Prices directory not found at {PRICES_DIR}")
        return []
    files = [f for f in os.listdir(PRICES_DIR) if f.endswith('_daily.csv')]
    return [f.replace('_daily.csv', '') for f in files]

def process_filing(filing, ticker, form_type):
    try:
        filing_date = filing.filing_date
        ticker_dir = os.path.join(FILINGS_DIR, ticker)
        os.makedirs(ticker_dir, exist_ok=True)
        file_path = os.path.join(ticker_dir, f"{ticker}_{form_type}_{filing_date}.txt")
        
        if os.path.exists(file_path):
            return True
            
        doc = filing.obj()
        if not doc:
            return False
            
        text_content = f"--- {form_type} FILING ({filing_date}) ---\n\n"
        
        if form_type == "10-K":
            item_1a = doc["Item 1A"]
            item_7 = doc["Item 7"]
            if item_1a: text_content += f"--- ITEM 1A: RISK FACTORS ---\n{item_1a}\n\n"
            if item_7: text_content += f"--- ITEM 7: MANAGEMENT'S DISCUSSION AND ANALYSIS ---\n{item_7}\n\n"
        elif form_type == "10-Q":
            item_1a = doc["Item 1A"]
            item_2 = doc["Item 2"]
            if item_1a: text_content += f"--- ITEM 1A: RISK FACTORS ---\n{item_1a}\n\n"
            if item_2: text_content += f"--- ITEM 2: MANAGEMENT'S DISCUSSION AND ANALYSIS ---\n{item_2}\n\n"
                
        if len(text_content.strip()) < 100:
            return False
            
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(text_content)
            
        return True
    except Exception as e:
        print(f"Error processing {form_type} for {ticker} on {filing.filing_date}: {e}")
        return False

def main():
    os.makedirs(FILINGS_DIR, exist_ok=True)
    set_identity("QuantLab User QuantLabUser@example.com")
    
    tickers = get_tickers()
    print(f"Found {len(tickers)} tickers to process.")
    
    ten_years_ago = datetime.today() - timedelta(days=365*10)
    ten_years_ago_str = ten_years_ago.strftime("%Y-%m-%d")
    
    progress_file = os.path.join(FILINGS_DIR, "ingestion_progress.txt")
    completed_tickers = set()
    if os.path.exists(progress_file):
        with open(progress_file, "r") as f:
            completed_tickers = set(line.strip() for line in f if line.strip())
            
    total_tickers = len(tickers)
    
    while tickers:
        ticker = tickers.pop(0)
        if ticker in completed_tickers:
            continue
            
        print(f"Processing {ticker} ({total_tickers - len(tickers)}/{total_tickers})...")
        success = False
        retry_count = 0
        
        while not success and retry_count < 10:
            try:
                company = Company(ticker)
                filings = company.get_filings(form=["10-K", "10-Q"])
                recent_filings = [f for f in filings if str(f.filing_date) >= ten_years_ago_str]
                
                for filing in recent_filings:
                    process_filing(filing, ticker, filing.form)
                    time.sleep(1.0) # Increased delay to respect rate limit
                    
                with open(progress_file, "a") as f:
                    f.write(ticker + "\n")
                print(f"Successfully processed {ticker}")
                success = True
                time.sleep(2.0)
            except Exception as e:
                err_str = str(e)
                print(f"Failed {ticker} on attempt {retry_count+1}: {e}")
                
                if "getaddrinfo failed" in err_str or "ConnectError" in err_str or "ReadTimeout" in err_str or "403" in err_str:
                    print("Network/Rate limit error. Sleeping for 10 minutes to reset limits...")
                    time.sleep(600)
                elif "Company not found" in err_str:
                    print(f"Company {ticker} not found, skipping permanently.")
                    with open(progress_file, "a") as f:
                        f.write(ticker + "\n")
                    success = True
                else:
                    time.sleep(30)
                retry_count += 1

if __name__ == "__main__":
    main()
