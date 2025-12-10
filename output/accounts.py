from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict, List, Tuple, Callable
import time

# Exceptions
class WalletError(Exception):
    """Base class for wallet/account related errors."""
    pass

class InsufficientFundsError(WalletError):
    """Raised when an operation would leave the cash balance negative."""
    pass

class InsufficientHoldingsError(WalletError):
    """Raised when attempting to sell more shares than held."""
    pass

class InvalidTransactionError(WalletError):
    """Raised for invalid (non-positive) transaction requests."""
    pass

class UnknownSymbolError(WalletError):
    """Raised when a price lookup cannot resolve the symbol."""
    pass

# Transaction type
class TransactionType(Enum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    BUY = "buy"
    SELL = "sell"

# Transaction record
@dataclass
class Transaction:
    tx_type: TransactionType
    timestamp: float
    symbol: Optional[str]
    quantity: Optional[int]
    price_at_transaction: float
    amount: float

# Price provider type alias
PriceProvider = Callable[[str], float]

def get_share_price(symbol: str) -> float:
    """Test-oriented price provider with fixed prices for known symbols."""
    prices = {
        "AAPL": 150.0,
        "TSLA": 200.0,
        "GOOGL": 250.0,
    }
    if symbol in prices:
        return prices[symbol]
    raise ValueError(f"Unknown symbol: {symbol}")

class Account:
    """A simple trading account tracking cash, holdings, and a chronological transaction history."""

    def __init__(self, username: str, initial_deposit: float, price_provider: PriceProvider = get_share_price) -> None:
        if initial_deposit < 0:
            raise InvalidTransactionError("Initial deposit must be non-negative")
        self.username: str = username
        self.cash_balance: float = float(initial_deposit)
        self.initial_deposit: float = float(initial_deposit)
        self.price_provider: PriceProvider = price_provider
        self.holdings: Dict[str, int] = {}
        self.transactions: List[Transaction] = []
        # Record the initial deposit as a history entry
        self._record_transaction(TransactionType.DEPOSIT, initial_deposit, symbol=None, quantity=None, price_at_transaction=0.0)

    def _lookup_price(self, symbol: str) -> float:
        try:
            return self.price_provider(symbol)
        except ValueError as e:
            raise UnknownSymbolError(str(e)) from e

    def _record_transaction(self, tx_type: TransactionType, amount: float, symbol: Optional[str], quantity: Optional[int], price_at_transaction: float) -> None:
        tx = Transaction(
            tx_type=tx_type,
            timestamp=time.time(),
            symbol=symbol,
            quantity=quantity,
            price_at_transaction=price_at_transaction,
            amount=amount,
        )
        self.transactions.append(tx)

    # Mutating operations
    def deposit(self, amount: float) -> None:
        """Deposit funds into the account to increase cash balance."""
        if amount <= 0:
            raise InvalidTransactionError("Deposit amount must be positive")
        self.cash_balance += amount
        self._record_transaction(TransactionType.DEPOSIT, amount, symbol=None, quantity=None, price_at_transaction=0.0)

    def withdraw(self, amount: float) -> None:
        """Withdraw funds from the account if sufficient balance exists."""
        if amount <= 0:
            raise InvalidTransactionError("Withdrawal amount must be positive")
        if self.cash_balance - amount < 0:
            raise InsufficientFundsError("Insufficient funds for withdrawal")
        self.cash_balance -= amount
        self._record_transaction(TransactionType.WITHDRAWAL, amount, symbol=None, quantity=None, price_at_transaction=0.0)

    def buy(self, symbol: str, quantity: int) -> None:
        """Purchase a quantity of shares of the given symbol using available cash."""
        if quantity <= 0:
            raise InvalidTransactionError("Buy quantity must be positive")
        price = self._lookup_price(symbol)
        total_cost = quantity * price
        if total_cost > self.cash_balance:
            raise InsufficientFundsError("Insufficient funds to buy")
        self.cash_balance -= total_cost
        self.holdings[symbol] = self.holdings.get(symbol, 0) + quantity
        self._record_transaction(TransactionType.BUY, -total_cost, symbol=symbol, quantity=quantity, price_at_transaction=price)

    def sell(self, symbol: str, quantity: int) -> None:
        """Sell a quantity of shares of the given symbol, increasing cash balance."""
        if quantity <= 0:
            raise InvalidTransactionError("Sell quantity must be positive")
        current = self.holdings.get(symbol, 0)
        if current < quantity:
            raise InsufficientHoldingsError("Not enough holdings to sell")
        price = self._lookup_price(symbol)
        proceeds = quantity * price
        self.cash_balance += proceeds
        new_qty = current - quantity
        if new_qty > 0:
            self.holdings[symbol] = new_qty
        else:
            self.holdings.pop(symbol, None)
        self._record_transaction(TransactionType.SELL, proceeds, symbol=symbol, quantity=quantity, price_at_transaction=price)

    # Reporting
    def get_portfolio_value(self) -> float:
        """Compute current total portfolio value: cash balance plus market value of holdings."""
        value = float(self.cash_balance)
        for symbol, qty in self.holdings.items():
            price = self._lookup_price(symbol)
            value += qty * price
        return value

    def get_profit_loss(self) -> float:
        """Profit or loss relative to the initial deposit, based on current portfolio value."""
        return self.get_portfolio_value() - self.initial_deposit

    def get_holdings(self) -> List[Tuple[str, int]]:
        """Return a sorted list of (symbol, quantity) for holdings with positive quantity."""
        return sorted((symbol, qty) for symbol, qty in self.holdings.items() if qty > 0)

    def list_transactions(self) -> List[Transaction]:
        """Return a shallow copy of the chronological transaction history."""
        return list(self.transactions)

    # Optional helper
    def serialize_transaction(self, tx: Transaction) -> dict:
        """Serialize a transaction to a JSON-friendly dict."""
        return {
            "type": tx.tx_type.value,
            "timestamp": tx.timestamp,
            "symbol": tx.symbol,
            "quantity": tx.quantity,
            "price_at_transaction": tx.price_at_transaction,
            "amount": tx.amount,
        }

if __name__ == "__main__":
    # Lightweight demonstration
    acc = Account("demo_user", 1000.0)
    print("Initial cash:", acc.cash_balance)
    acc.deposit(500.0)
    acc.buy("AAPL", 3)
    acc.sell("AAPL", 1)
    print("Portfolio value:", acc.get_portfolio_value())
    print("Holdings:", acc.get_holdings())
    print("Profit/Loss:", acc.get_profit_loss())
    for t in acc.list_transactions():
        print(acc.serialize_transaction(t))