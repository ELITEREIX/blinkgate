from src.config import settings
from src.db.models import init_db
from src.data.fetcher import DataFetcher
from src.backtest.strategy import SMACrossoverStrategy

def check_infrastructure():
    print("--- Infrastructure Checks ---")
    print(f"Database URL: {settings.database_url}")
    print("Since we are running in the sandbox environment without external docker components,")
    print("we are using an SQLite file for persistence tests instead of TimescaleDB.")
    print("Redis and RabbitMQ checks are skipped for this local iteration.")
    print("-----------------------------\n")

def main():
    check_infrastructure()

    # 1. Initialize DB
    print("[1/4] Initializing Database...")
    init_db()

    # 2. Fetch Data
    symbol = "SPY"
    # To get a 50/200 SMA cross to actually trigger, we need more than 6 months of data.
    # We will fetch a few years of SPY.
    start_date = "2020-01-01"
    end_date = "2023-12-31"

    print(f"\n[2/4] Fetching and Validating Data for {symbol}...")
    fetcher = DataFetcher(symbol)
    df = fetcher.fetch_historical(start_date, end_date)
    fetcher.validate_and_save(df)

    # 3. Load Data from DB
    print("\n[3/4] Loading Data from Database for Backtest...")
    df_db = fetcher.load_from_db()
    print(f"Loaded {len(df_db)} records. Dates: {df_db['timestamp'].min()} to {df_db['timestamp'].max()}")

    # 4. Run Backtest
    print("\n[4/4] Running Backtest (50 SMA vs 200 SMA)...")
    strategy = SMACrossoverStrategy(df_db, fast_window=50, slow_window=200)
    portfolio = strategy.run()

    print("\n=== Backtest Results ===")
    print("Initial Value: $10,000.00")
    print(f"Final Value:   ${portfolio.final_value():.2f}")
    print(f"Total Return:  {portfolio.total_return() * 100:.2f}%")
    print(f"Sharpe Ratio:  {portfolio.sharpe_ratio():.2f}")
    print(f"Max Drawdown:  {portfolio.max_drawdown() * 100:.2f}%")

if __name__ == "__main__":
    main()
