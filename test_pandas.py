import pandas as pd
data_path = r"c:\Users\NITRO V\OneDrive\Documents\Quant Agent\data\prices\AAPL_daily.csv"
df = pd.read_csv(data_path, header=[0, 1], index_col=0, parse_dates=True)
df.columns = df.columns.droplevel(1)
print(df.head())
