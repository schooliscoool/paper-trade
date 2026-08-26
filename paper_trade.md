# Paper Trading Platform - Consolidated Requirements

## Goal

Build a Python-based paper trading application for Indian stocks using Streamlit, SQLite, and the existing market-data and persistence services.

## Watchlist

- Display the stocks currently in the watchlist.
- Display each stock's symbol and company name.
- Display the current price and existing market metrics.
- Display three additional closing-price columns:
  - Close (1 day ago)
  - Close (2 days ago)
  - Close (3 days ago)
- Retrieve the three most recent available closing prices from market-data history.
- Display the historical closing prices in newest-to-oldest order.
- Update the current price and all three historical closing prices whenever the user presses **Refresh Prices**.
- Preserve the existing watchlist management behavior, including adding and removing stocks.

## Store Price Information

- Provide a **Store price** button for every stock in the watchlist.
- When the button is clicked, store:
  - The stock symbol/name
  - The current price shown for that stock
  - The date and time when storage was initiated
- Disable the button when no current price is available rather than storing an invalid record.
- Each click creates a separate stored record, including when the same stock is stored multiple times.

## Persistence and Memory

- Store price records persistently in SQLite, not only in Streamlit session state.
- Use the application's configured database path: `data/paper_trader.db`.
- Ensure the storage table is created automatically when the persistence layer connects to the database.
- Retain stored records across Streamlit reruns, refreshes, and application restarts.
- Load stored price records from SQLite whenever the application runs.
- Display a **Stored Price History** section containing each stored stock, price, and capture timestamp.

## Remove Stored Prices

- Provide a **Remove** button for every stored price record.
- Delete only the selected record, identified by its unique database ID.
- Do not delete other records for the same stock.
- Refresh the stored-price history after deletion.
- Show a message when no stored prices exist.

## Existing Paper-Trading MVP

- Support a watchlist of up to 10 stocks.
- Support simulated BUY and SELL orders only.
- Make starting cash configurable.
- Show cash balance, portfolio value, today's P/L, and overall P/L.
- Show portfolio holdings and transaction history.
- Do not integrate with a real broker.

## Data Model

### `stock_price_captures`

- `id`: unique record identifier
- `stock_name`: normalized stock symbol/name
- `price`: stored price
- `captured_at`: date and time storage was initiated

## Acceptance Criteria

1. The watchlist shows three historical closing-price columns.
2. Pressing **Refresh Prices** refreshes those values.
3. Each watchlist row has a working **Store price** button.
4. Clicking the button creates a durable record with stock name, price, and timestamp.
5. Stored records remain available after an app restart.
6. Each stored record has its own **Remove** action.
7. Removing one record leaves all other records unchanged.
8. Missing quotes cannot create invalid stored-price records.
