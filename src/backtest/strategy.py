import pandas as pd
import vectorbt as vbt

class SMACrossoverStrategy:
    def __init__(self, df: pd.DataFrame, fast_window: int = 50, slow_window: int = 200):
        # We need a datetime index for vectorbt to produce properly formatted charts/stats
        self.df = df.copy()
        if 'timestamp' in self.df.columns:
            self.df.set_index('timestamp', inplace=True)

        self.close_prices = self.df['close']
        self.fast_window = fast_window
        self.slow_window = slow_window

    def run(self):
        # Compute SMAs
        fast_sma = vbt.MA.run(self.close_prices, window=self.fast_window)
        slow_sma = vbt.MA.run(self.close_prices, window=self.slow_window)

        # Generate signals:
        # Buy when fast SMA crosses above slow SMA
        # Sell when fast SMA crosses below slow SMA
        entries = fast_sma.ma_crossed_above(slow_sma)
        exits = fast_sma.ma_crossed_below(slow_sma)

        # Run Portfolio simulation
        portfolio = vbt.Portfolio.from_signals(
            self.close_prices,
            entries,
            exits,
            init_cash=10000,
            fees=0.001,  # 0.1% commission
            freq='1D'    # Set frequency for annualization calculations
        )

        return portfolio
