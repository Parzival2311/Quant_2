import os

def get_size(start_path):
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(start_path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            if not os.path.islink(fp):
                total_size += os.path.getsize(fp)
    return total_size

prices_dir = r'c:\Users\NITRO V\OneDrive\Documents\Quant Agent\data\prices'
filings_dir = r'c:\Users\NITRO V\OneDrive\Documents\Quant Agent\data\filings'

total_tickers = len([f for f in os.listdir(prices_dir) if f.endswith('_daily.csv')])
filings_size = get_size(filings_dir)
completed_tickers = 72

avg_size = filings_size / completed_tickers if completed_tickers > 0 else 0
projected_size = avg_size * total_tickers

print(f"Total Tickers: {total_tickers}")
print(f"Current Filings Size: {filings_size / (1024*1024):.2f} MB")
print(f"Average Size per Company: {avg_size / (1024*1024):.2f} MB")
print(f"Projected Total Size: {projected_size / (1024*1024*1024):.2f} GB")
