Overview
- Module name: accounts
- Purpose: A self-contained Python module that models a single user trading account. It tracks cash balance, share holdings, and a chronological transaction history. It provides buy/sell operations with validation, deposit/withdrawal operations, and portfolio reporting (value, profit/loss, holdings, and full transaction log).
- Constraints: No external dependencies beyond the Python standard library. A test-friendly price retrieval interface is included (get_share_price) with a fixed test price map for AAPL, TSLA, and GOOGL.

External interface
- get_share_price(symbol: str) -> float
  - Returns the current price for the given symbol.
  - Test implementation (within this module):
    - AAPL -> 150.0
    - TSLA -> 200.0
    - GOOGL -> 250.0
  - Unknown symbols raise ValueError

Module structure (high level)
- Exceptions
- Enum: TransactionType
- Dataclass: Transaction
- Type alias: PriceProvider
- Function: get_share_price(symbol: str) -> float
- Class: Account
  - Core data: username, cash_balance, initial_deposit, price_provider, holdings, transactions
  - Core methods: __init__, deposit, withdraw, buy, sell, get_portfolio_value, get_profit_loss, get_holdings, list_transactions
  - Internal helpers: _record_transaction
- Usage/Demos: brief code snippet to demonstrate typical flows

Detailed Class/Method Design

1) Exceptions
- Purpose: Provide clear error signaling for validation failures and invalid operations.
Code signatures (descriptive):
- class WalletError(Exception): pass
- class InsufficientFundsError(WalletError): pass
- class InsufficientHoldingsError(WalletError): pass
- class InvalidTransactionError(WalletError): pass
- class UnknownSymbolError(WalletError): pass

2) Enum: TransactionType
- Purpose: Distinguish transaction kinds in a uniform way.
Code signature:
- class TransactionType(Enum):
  - DEPOSIT = "deposit"
  - WITHDRAWAL = "withdrawal"
  - BUY = "buy"
  - SELL = "sell"

3) Dataclass: Transaction
- Purpose: Represent a single financial event in the account’s history.
Code signature:
- @dataclass
  class Transaction:
      tx_type: TransactionType
      timestamp: float  # epoch seconds
      symbol: Optional[str]
      quantity: Optional[int]
      price_at_transaction: float
      amount: float      # cash flow: positive for deposits/sells, negative for withdrawals/buys
      # Optional human-friendly description could be derived from tx_type

- Field semantics:
  - tx_type: one of DEPOSIT, WITHDRAWAL, BUY, SELL
  - timestamp: time of the transaction (float seconds since epoch)
  - symbol: stock symbol involved (or None for deposits/withdrawals)
  - quantity: number of shares involved (or None for non-trade actions)
  - price_at_transaction: price per share at time of trade (0.0 for deposits/withdrawals)
  - amount: cash flow amount associated with the transaction
    - Deposits: +amount
    - Withdrawals: -amount
    - Buys: -price*quantity
    - Sells: +price*quantity

4) Type alias: PriceProvider
- Purpose: Abstraction for price lookup to enable swapping in tests or real price feeds.
Code signature:
- from typing import Callable
- PriceProvider = Callable[[str], float]

5) Function: get_share_price
- Purpose: External interface for retrieving current share prices (test-oriented in this module).
Code signature:
- def get_share_price(symbol: str) -> float

- Test implementation (in-module):
  - Prices:
    - "AAPL": 150.0
    - "TSLA": 200.0
    - "GOOGL": 250.0
  - Unknown symbol -> raise ValueError

6) Class: Account
- Purpose: Core domain object representing a single user’s trading account.
- Initialization signature:
Code signature:
- class Account:
  - def __init__(
      self,
      username: str,
      initial_deposit: float,
      price_provider: PriceProvider = get_share_price
    ) -> None

- Core data members (internal state):
  - username: str
  - cash_balance: float
  - initial_deposit: float
  - price_provider: PriceProvider
  - holdings: Dict[str, int]  # symbol -> quantity (positive integers)
  - transactions: List[Transaction]
  - Optional internal sequence or time-based ordering is handled via timestamp in Transaction

- Core methods (with details and return types):
Code signatures and behavior descriptions:

- def deposit(self, amount: float) -> None
  - Validate amount > 0; otherwise raise InvalidTransactionError
  - cash_balance += amount
  - _record_transaction(TransactionType.DEPOSIT, amount, symbol=None, quantity=None, price_at_transaction=0.0)

- def withdraw(self, amount: float) -> None
  - Validate amount > 0; otherwise raise InvalidTransactionError
  - If cash_balance - amount < 0: raise InsufficientFundsError
  - cash_balance -= amount
  - _record_transaction(TransactionType.WITHDRAWAL, amount, symbol=None, quantity=None, price_at_transaction=0.0)

- def buy(self, symbol: str, quantity: int) -> None
  - Validate quantity > 0; otherwise raise InvalidTransactionError
  - price = price_provider(symbol)  # may raise ValueError/UnknownSymbolError
  - total_cost = quantity * price
  - If total_cost > cash_balance: raise InsufficientFundsError
  - cash_balance -= total_cost
  - holdings[symbol] = holdings.get(symbol, 0) + quantity
  - _record_transaction(TransactionType.BUY, -total_cost, symbol, quantity, price)

- def sell(self, symbol: str, quantity: int) -> None
  - Validate quantity > 0; otherwise raise InvalidTransactionError
  - current = holdings.get(symbol, 0)
  - If current < quantity: raise InsufficientHoldingsError
  - price = price_provider(symbol)
  - proceeds = quantity * price
  - cash_balance += proceeds
  - new_qty = current - quantity
  - If new_qty > 0: holdings[symbol] = new_qty else: del holdings[symbol]
  - _record_transaction(TransactionType.SELL, proceeds, symbol, quantity, price)

- def get_portfolio_value(self) -> float
  - value = cash_balance
  - For each (symbol, qty) in holdings: price = price_provider(symbol); value += qty * price
  - Return value

- def get_profit_loss(self) -> float
  - portfolio_value = self.get_portfolio_value()
  - return portfolio_value - self.initial_deposit

- def get_holdings(self) -> List[Tuple[str, int]]
  - Return a sorted list of (symbol, quantity) for symbols with quantity > 0
  - Example: sorted([(s, q) for s, q in holdings.items() if q > 0], key=lambda x: x[0])

- def list_transactions(self) -> List[Transaction]
  - Return a shallow copy of the transactions list in chronological order
  - Transactions are appended in chronological order via _record_transaction

- Internal helper: def _record_transaction(self, tx_type: TransactionType, amount: float, symbol: Optional[str], quantity: Optional[int], price_at_transaction: float) -> None
  - Create Transaction with current time: timestamp = time.time()
  - Append to self.transactions
  - Optional: enforce an invariant or log

- Optional utilities for UI friendliness:
  - def serialize_transaction(self, tx: Transaction) -> dict
    - Returns a serializable dict: {
        "type": tx.tx_type.value,
        "timestamp": tx.timestamp,
        "symbol": tx.symbol,
        "quantity": tx.quantity,
        "price_at_transaction": tx.price_at_transaction,
        "amount": tx.amount
      }

- Notes on data flow and correctness:
  - Each buy reduces cash_balance by quantity * price
  - Each sell increases cash_balance by quantity * price
  - Holdings map is kept in sync with buys/sells
  - Portfolio value uses current prices via price_provider
  - Profit/loss is computed against the initial_deposit
  - All mutating operations append a Transaction entry to support full history

Assumptions and design choices
- All monetary values are floats. In a production scenario, you might want Decimal for exact arithmetic; for the purposes of this design, float suffices for demonstration and testing.
- Price provider is a pluggable dependency. The default is the provided test get_share_price to ensure the module is fully self-contained and test-friendly.
- The initial deposit is recorded as a DEPOSIT transaction during Account initialization for an auditable history from the outset.
- Timestamps are in epoch seconds (float). If real-time precision is not required, timestamps can be treated as a sequence order when needed.
- Unknown symbols cause a ValueError from the price provider; the Account class can translate that into UnknownSymbolError for consistent error signaling if desired.

Code snippet: signatures and core definitions (for quick reference)
- from __future__ import annotations
- from dataclasses import dataclass
- from enum import Enum
- from typing import Optional, Dict, List, Tuple, Callable
- import time

- class WalletError(Exception): pass
- class InsufficientFundsError(WalletError): pass
- class InsufficientHoldingsError(WalletError): pass
- class InvalidTransactionError(WalletError): pass
- class UnknownSymbolError(WalletError): pass

- class TransactionType(Enum):
  - DEPOSIT = "deposit"
  - WITHDRAWAL = "withdrawal"
  - BUY = "buy"
  - SELL = "sell"

- @dataclass
  - class Transaction:
      tx_type: TransactionType
      timestamp: float
      symbol: Optional[str]
      quantity: Optional[int]
      price_at_transaction: float
      amount: float

- PriceProvider = Callable[[str], float]

- def get_share_price(symbol: str) -> float
  - prices = {"AAPL": 150.0, "TSLA": 200.0, "GOOGL": 250.0}
  - if symbol in prices: return prices[symbol]
  - raise ValueError(f"Unknown symbol: {symbol}")

- class Account:
  - def __init__(self, username: str, initial_deposit: float, price_provider: PriceProvider = get_share_price) -> None
  - def deposit(self, amount: float) -> None
  - def withdraw(self, amount: float) -> None
  - def buy(self, symbol: str, quantity: int) -> None
  - def sell(self, symbol: str, quantity: int) -> None
  - def get_portfolio_value(self) -> float
  - def get_profit_loss(self) -> float
  - def get_holdings(self) -> List[Tuple[str, int]]
  - def list_transactions(self) -> List[Transaction]
  - def _record_transaction(self, tx_type: TransactionType, amount: float, symbol: Optional[str], quantity: Optional[int], price_at_transaction: float) -> None
  - (Optional) def serialize_transaction(self, tx: Transaction) -> dict -> dict

Usage Examples
- Basic flow (illustrative; code blocks show intended usage, not execution here):

Example: Creating an account with an initial deposit
- from accounts import Account
- acc = Account(username="trader_01", initial_deposit=1000.0)

- acc.get_portfolio_value()  # 1000.0 initially
- acc.get_profit_loss()      # 0.0 initially (portfolio value equals initial deposit)

Depositing funds
- acc.deposit(500.0)
- assert acc.cash_balance == 1500.0
- acc.list_transactions() contains a DEPOSIT transaction with amount 500.0

Buying shares
- acc.buy("AAPL", 4)    # price AAPL = 150.0 from test provider
- cash_effect = 4 * 150.0 = 600.0
- acc.cash_balance == 900.0
- acc.get_holdings() == [("AAPL", 4)]
- acc.list_transactions() includes a BUY transaction with symbol "AAPL", quantity 4, price 150.0, amount -600.0

Selling shares
- acc.sell("AAPL", 2)   # price 150.0
- proceeds = 2 * 150.0 = 300.0
- acc.cash_balance == 1200.0
- acc.get_holdings() == [("AAPL", 2)]
- acc.list_transactions() includes a SELL transaction with symbol "AAPL", quantity 2, price 150.0, amount 300.0

Portfolio reporting
- total_value = acc.get_portfolio_value()
  - cash_balance + sum(qty * price(symbol))
  - For remaining 2 AAPL at 150.0: 2*150.0 = 300.0
  - total_value = 1200.0 + 300.0 = 1500.0
- profit_loss = acc.get_profit_loss()
  - 1500.0 - initial_deposit(1000.0) = 500.0

- holdings_report = acc.get_holdings()
  - [("AAPL", 2)]
- transactions_report = acc.list_transactions()
  - chronological list of all deposits, withdrawals, buys, sells with their details

Edge cases and error handling examples
- Withdraw more than cash: raises InsufficientFundsError
- Buy with insufficient cash: raises InsufficientFundsError
- Buy unknown symbol: raises ValueError or UnknownSymbolError (if you wrap it)
- Sell more than holdings: raises InsufficientHoldingsError
- Negative or zero amounts/quantities: raises InvalidTransactionError

Testing notes and how to extend
- Unit tests can instantiate Account with the default test price provider and simulate deposits, buys, sells, and withdrawals.
- Tests should verify:
  - Correct cash balance adjustments after each operation
  - Correct holdings state after buys/sells
  - Correct transaction history ordering and contents
  - Correct portfolio value calculation when price_provider returns varying prices
- You can inject alternative price providers for deterministic testing (e.g., a price map that changes over time).

UI demo ideas (optional)
- A simple text-based UI that prompts for commands: deposit, withdraw, buy, sell, report
- The module can be integrated with a minimal CLI or GUI layer that calls Account methods and formats serialized transaction data for display.

Assumptions
- Prices are provided in the local currency (consistent with deposits and withdrawals).
- The module is designed for a single user/account instance (as required).
- The initial_deposit is considered part of the historical timeline and contributes to the profit/loss calculation.

Notes for maintainers
- If you plan to extend to multiple users, consider separating persistence (e.g., JSON/DB) and adding a lightweight UserAccountManager to create/load accounts, while keeping Account as the core domain model.
- Consider switching to Decimal for monetary arithmetic if you plan real-world financial fidelity.

Sample Minimal UI-Ready Demo (inline with the module)
- The example below uses the test price provider and demonstrates a simple flow (written as an illustrative snippet to accompany the design).

- Example snippet:
  - from accounts import Account
  - acc = Account("demo_user", 1000.0)
  - acc.deposit(500.0)
  - acc.buy("AAPL", 3)
  - acc.sell("AAPL", 1)
  - value = acc.get_portfolio_value()
  - pnl = acc.get_profit_loss()
  - holdings = acc.get_holdings()
  - txs = acc.list_transactions()

End of design