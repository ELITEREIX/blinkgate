import pandera.pandas as pa
from pandera.typing import Series

class OHLCVSchema(pa.DataFrameModel):
    timestamp: Series[pa.DateTime] = pa.Field(nullable=False)
    open: Series[float] = pa.Field(nullable=False)
    high: Series[float] = pa.Field(nullable=False)
    low: Series[float] = pa.Field(nullable=False)
    close: Series[float] = pa.Field(nullable=False)
    volume: Series[float] = pa.Field(nullable=False, ge=0)
    symbol: Series[str] = pa.Field(nullable=False)

    @classmethod
    @pa.dataframe_check
    def check_high_low(cls, df):
        return (df['high'] >= df['low']).all()

    @classmethod
    @pa.dataframe_check
    def check_high_open(cls, df):
        return (df['high'] >= df['open']).all()

    @classmethod
    @pa.dataframe_check
    def check_high_close(cls, df):
        return (df['high'] >= df['close']).all()

    @classmethod
    @pa.dataframe_check
    def check_low_open(cls, df):
        return (df['low'] <= df['open']).all()

    @classmethod
    @pa.dataframe_check
    def check_low_close(cls, df):
        return (df['low'] <= df['close']).all()

    class Config:
        coerce = True # Try to coerce types
