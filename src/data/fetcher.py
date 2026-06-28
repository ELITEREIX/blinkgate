import yfinance as yf
import pandas as pd
from src.data.validator import OHLCVSchema
from src.db.database import SessionLocal
from src.db.models import OHLCV

class DataFetcher:
    def __init__(self, symbol: str):
        self.symbol = symbol

    def fetch_historical(self, start_date: str, end_date: str) -> pd.DataFrame:
        print(f"Fetching data for {self.symbol} from {start_date} to {end_date}...")
        ticker = yf.Ticker(self.symbol)
        df = ticker.history(start=start_date, end=end_date)

        if df.empty:
            raise ValueError(f"No data found for {self.symbol}.")

        # Standardize column names
        df.reset_index(inplace=True)
        df.rename(columns={
            'Date': 'timestamp',
            'Open': 'open',
            'High': 'high',
            'Low': 'low',
            'Close': 'close',
            'Volume': 'volume'
        }, inplace=True)

        df['symbol'] = self.symbol

        # Ensure UTC timezone for timestamp
        if df['timestamp'].dt.tz is not None:
             df['timestamp'] = df['timestamp'].dt.tz_convert('UTC')
        else:
             df['timestamp'] = df['timestamp'].dt.tz_localize('UTC')

        # Select and order columns
        df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume', 'symbol']]

        return df

    def validate_and_save(self, df: pd.DataFrame) -> None:
        print("Validating data...")
        try:
            validated_df = OHLCVSchema.validate(df)
        except Exception as e:
            print("Data validation failed!")
            raise e

        print("Saving data to DB...")
        db = SessionLocal()
        try:
            records = validated_df.to_dict(orient="records")
            # Clear existing data for symbol to keep MVP simple and idempotent
            db.query(OHLCV).filter(OHLCV.symbol == self.symbol).delete()
            # Mypy wants dict[str, Any] but pandas to_dict returns dict[Hashable, Any]. Cast explicitly.
            db.bulk_insert_mappings(OHLCV, [dict(zip(map(str, r.keys()), r.values())) for r in records])
            db.commit()
            print(f"Successfully saved {len(records)} records for {self.symbol}.")
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()

    def load_from_db(self) -> pd.DataFrame:
        db = SessionLocal()
        try:
            query = db.query(OHLCV).filter(OHLCV.symbol == self.symbol).order_by(OHLCV.timestamp.asc())
            # Provide engine directly to read_sql
            from src.db.database import engine
            df = pd.read_sql(query.statement, engine)
            return df
        finally:
            db.close()
