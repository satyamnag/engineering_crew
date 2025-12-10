import sys
import warnings
import os
from datetime import datetime

from engineering_crew.crew import EngineeringCrew

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

os.makedirs('output', exist_ok=True)

requirements = """
requirements:
  overview: >
    A simple account management system for a trading simulation platform. The system manages a single user's account,
    tracking cash balance, share holdings, and transaction history. All operations must be performed within a self-contained
    Python module, with a provided test implementation for share price retrieval.

  core_features:
    account_management:
      - Allow creation of a user account with a username and an initial deposit amount, establishing the starting cash balance.
      - Support depositing additional funds to increase the cash balance.
      - Support withdrawing funds, subject to validation constraints.

    trading_operations:
      - Record buy transactions: Specify stock symbol and quantity; deduct cost (quantity * current price) from cash balance.
      - Record sell transactions: Specify stock symbol and quantity; add proceeds (quantity * current price) to cash balance and reduce holdings.

    portfolio_reporting:
      - Calculate total portfolio value: Current cash balance plus the market value of all share holdings (sum over symbols: quantity * get_share_price(symbol)).
      - Compute profit or loss: Total portfolio value minus the initial deposit amount.
      - Report current holdings: List of symbols with their quantities (only include symbols with positive quantities).
      - Report current profit or loss: As a single numeric value, positive for profit, negative for loss.
      - List all transactions: Chronological history including type (deposit, withdrawal, buy, sell), timestamp (or sequence order if no real time), details (amount, symbol, quantity, price at time of transaction).

  validation_constraints:
    - Prevent withdrawals that would result in a negative cash balance.
    - Prevent buy orders where the required cost (quantity * get_share_price(symbol)) exceeds the current cash balance.
    - Prevent sell orders for a quantity exceeding the current holdings for that symbol.
    - All operations must raise appropriate exceptions or return error indicators for invalid actions.

  external_interface:
    share_price_retrieval:
      - The system must integrate with an external function get_share_price(symbol: str) -> float, which returns the current price for the given stock symbol.
      - Include a test implementation of get_share_price that returns fixed prices: AAPL=150.0, TSLA=200.0, GOOGL=250.0; raise ValueError for unknown symbols.
"""

module_name = "accounts"
class_name = "Account"

def run():
    """
    Run the crew.
    """
    inputs = {
        'requirements': requirements,
        'module_name': module_name,
        'class_name': class_name,
    }

    try:
        EngineeringCrew().crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")

if __name__ == "__main__":
    run()