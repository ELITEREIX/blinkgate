import pandas as pd
import pytest
from src.backtest.strategy import SMACrossoverStrategy

def test_sma_strategy():
    # Linear price increase will never have a fast cross below slow. Let's make an oscillating price.
    import numpy as np
    dates = pd.date_range("2023-01-01", periods=100)
    prices = np.sin(np.linspace(0, 4 * np.pi, 100)) * 10 + 100 # Sine wave around 100
    data = {"close": prices, "timestamp": dates}
    df = pd.DataFrame(data)

    # Very short windows to trigger crossed signals on small dataframe
    strategy = SMACrossoverStrategy(df, fast_window=5, slow_window=10)
    portfolio = strategy.run()

    # There should be trades happening
    assert portfolio.trades.count() > 0

if __name__ == "__main__":
    pytest.main(["-v", "tests.py"])
