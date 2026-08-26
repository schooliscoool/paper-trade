import sqlite3
from pathlib import Path
from typing import Dict, List, Optional


def _connect(db_path: Optional[Path | str] = None) -> sqlite3.Connection:
    path = Path(db_path or "data/paper_trader.db")
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS app_state (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            transaction_type TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            transaction_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS portfolio_snapshot (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            average_purchase_price REAL NOT NULL,
            maximum_purchase_price REAL NOT NULL,
            minimum_purchase_price REAL NOT NULL,
            current_price REAL NOT NULL,
            unrealized_pnl REAL NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL UNIQUE,
            company TEXT NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS stock_price_captures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_name TEXT NOT NULL,
            price REAL NOT NULL,
            captured_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.commit()
    return connection


def save_trade(db_path: Optional[Path | str], trade: Dict[str, object]) -> None:
    connection = _connect(db_path)
    connection.execute(
        "INSERT INTO transactions (symbol, transaction_type, quantity, price) VALUES (?, ?, ?, ?)",
        (trade["symbol"].upper(), trade["transaction_type"].upper(), int(trade["quantity"]), float(trade["price"])),
    )
    connection.commit()
    connection.close()


def load_transactions(db_path: Optional[Path | str], state_only: bool = False) -> List[Dict[str, object]] | Dict[str, float]:
    connection = _connect(db_path)
    if state_only:
        rows = {
            "starting_cash": float(connection.execute("SELECT value FROM app_state WHERE key='starting_cash'").fetchone()[0]) if connection.execute("SELECT 1 FROM app_state WHERE key='starting_cash'").fetchone() else 100000.0,
            "cash_balance": float(connection.execute("SELECT value FROM app_state WHERE key='cash_balance'").fetchone()[0]) if connection.execute("SELECT 1 FROM app_state WHERE key='cash_balance'").fetchone() else 100000.0,
        }
        connection.close()
        return rows

    rows = connection.execute("SELECT symbol, transaction_type, quantity, price, transaction_time FROM transactions ORDER BY id").fetchall()
    transactions = [
        {
            "symbol": row["symbol"],
            "transaction_type": row["transaction_type"],
            "quantity": row["quantity"],
            "price": row["price"],
            "transaction_time": row["transaction_time"],
        }
        for row in rows
    ]
    connection.close()
    return transactions


def save_state(db_path: Optional[Path | str], starting_cash: float, cash_balance: float) -> None:
    connection = _connect(db_path)
    connection.execute("INSERT OR REPLACE INTO app_state (key, value) VALUES ('starting_cash', ?)", (str(starting_cash),))
    connection.execute("INSERT OR REPLACE INTO app_state (key, value) VALUES ('cash_balance', ?)", (str(cash_balance),))
    connection.commit()
    connection.close()


def save_portfolio_snapshot(db_path: Optional[Path | str], holdings: List[Dict[str, object]]) -> None:
    connection = _connect(db_path)
    connection.execute("DELETE FROM portfolio_snapshot")
    for row in holdings:
        connection.execute(
            "INSERT INTO portfolio_snapshot (symbol, quantity, average_purchase_price, maximum_purchase_price, minimum_purchase_price, current_price, unrealized_pnl) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                row["symbol"].upper(),
                int(row["quantity"]),
                float(row["average_purchase_price"]),
                float(row["maximum_purchase_price"]),
                float(row["minimum_purchase_price"]),
                float(row["current_price"]),
                float(row["unrealized_pnl"]),
            ),
        )
    connection.commit()
    connection.close()


def add_watchlist_symbol(db_path: Optional[Path | str], symbol: str, company: str) -> None:
    connection = _connect(db_path)
    connection.execute(
        "INSERT OR IGNORE INTO watchlist (symbol, company) VALUES (?, ?)",
        (symbol.upper(), company),
    )
    connection.commit()
    connection.close()


def remove_watchlist_symbol(db_path: Optional[Path | str], symbol: str) -> None:
    connection = _connect(db_path)
    connection.execute("DELETE FROM watchlist WHERE symbol = ?", (symbol.upper(),))
    connection.commit()
    connection.close()


def save_stock_price_capture(
    db_path: Optional[Path | str], stock_name: str, price: float
) -> None:
    connection = _connect(db_path)
    connection.execute(
        "INSERT INTO stock_price_captures (stock_name, price) VALUES (?, ?)",
        (stock_name.upper(), float(price)),
    )
    connection.commit()
    connection.close()


def remove_stock_price_capture(db_path: Optional[Path | str], capture_id: int) -> None:
    connection = _connect(db_path)
    connection.execute("DELETE FROM stock_price_captures WHERE id = ?", (int(capture_id),))
    connection.commit()
    connection.close()


def load_stock_price_captures(db_path: Optional[Path | str]) -> List[Dict[str, object]]:
    connection = _connect(db_path)
    rows = connection.execute(
        "SELECT id, stock_name, price, captured_at FROM stock_price_captures ORDER BY id"
    ).fetchall()
    captures = [
        {
            "id": row["id"],
            "stock_name": row["stock_name"],
            "price": row["price"],
            "captured_at": row["captured_at"],
        }
        for row in rows
    ]
    connection.close()
    return captures


def load_watchlist(db_path: Optional[Path | str]) -> List[Dict[str, object]]:
    connection = _connect(db_path)
    rows = connection.execute("SELECT symbol, company FROM watchlist ORDER BY id").fetchall()
    watchlist = [{"symbol": row["symbol"], "company": row["company"]} for row in rows]
    connection.close()
    return watchlist
