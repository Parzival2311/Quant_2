import backtrader as bt
import pandas as pd

df = pd.read_csv('data/prices/AAPL_daily.csv', header=[0,1], index_col=0, parse_dates=True)
df.columns = df.columns.droplevel(1)
data = bt.feeds.PandasData(dataname=df)

cerebro = bt.Cerebro()
cerebro.adddata(data)
cerebro.broker.set_coc(True)

class Strat(bt.Strategy):
    def next(self):
        if not self.position:
            self.order_target_percent(target=0.95, exectype=bt.Order.Close)

cerebro.addstrategy(Strat)
cerebro.run()
print('Done')
