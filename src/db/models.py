from sqlalchemy import Column, String, Float, DateTime
from src.db.database import Base, engine

class OHLCV(Base):
    __tablename__ = "ohlcv"

    symbol = Column(String, primary_key=True, index=True)
    timestamp = Column(DateTime, primary_key=True, index=True)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)

def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully.")
