from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func

from .base import Base


class WatchlistItem(Base):
    __tablename__ = "watchlist"

    id = Column(Integer, primary_key=True)
    symbol = Column(String(20), nullable=False, unique=True)
    company = Column(String(100), nullable=False)
    added_date = Column(DateTime, server_default=func.now())


class StockSnapshot(Base):
    __tablename__ = "stock_snapshot"

    symbol = Column(String(20), primary_key=True)
    current_price = Column(Float, nullable=False)
    previous_open = Column(Float, nullable=False)
    previous_close = Column(Float, nullable=False)
    week52_high = Column(Float, nullable=False)
    week52_low = Column(Float, nullable=False)
    pe_ratio = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)
    market_cap = Column(Float, nullable=False)
    updated_time = Column(DateTime, server_default=func.now())


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True)
    symbol = Column(String(20), nullable=False)
    transaction_type = Column(String(10), nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    transaction_time = Column(DateTime, server_default=func.now())


class PortfolioPosition(Base):
    __tablename__ = "portfolio"

    symbol = Column(String(20), primary_key=True)
    quantity = Column(Integer, nullable=False)
    average_cost = Column(Float, nullable=False)
    highest_purchase = Column(Float, nullable=False)
    lowest_purchase = Column(Float, nullable=False)
    current_value = Column(Float, nullable=False)
