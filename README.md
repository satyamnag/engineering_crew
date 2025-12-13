# 🏛️ Architecture (CrewAI Workflow)

This project is the **CrewAI-orchestrated system** that collaboratively builds the entire trading simulation account platform.  
CrewAI coordinates a team of specialized AI agents, each responsible for a different layer of the project:

### **Lead Engineer Agent (gpt-5-nano)**
- Designed the overall architecture in 'output/accounts_design.md'
- Defined class structure, module responsibilities, and data flow

### **Backend Engineer Agent (gpt-5-nano)**
- Implemented the core backend module: 'accounts_design.md'
- Built the 'output/accounts.py' system, trading logic, validation, and reporting

### **Frontend Engineer Agent (gpt-5-nano)**
- Created the Gradio UI: 'output/app.py'
- Built interactive components for account creation, deposits/withdrawals, trading, and summaries

### **Test Engineer Agent (gpt-5-nano)**
- Developed the automated test suite: 'output/test_accounts.py'
- Ensured correctness of account operations and trading logic


## 📈 Trading Simulation Account Manager

A simple, self-contained **trading simulation platform** built using **CrewAI**.  
The system includes:

- A backend trading engine (`accounts.py`)
- A Gradio UI (`app.py`)
- Automated unit tests (`test_accounts.py`)

Users can create accounts, manage cash, trade stocks, and view portfolio/transaction reports.

---

## 🚀 Features

### **Account Management**
- Create accounts with username (user ID) and initial deposit  
- Deposit and withdraw funds
- Prevent negative balances

### **Trading**
- Buy and sell stocks: **AAPL**, **TSLA**, **GOOGL**
- Real-time price lookup via `get_share_price()`
  - Test prices:
    - AAPL → $150  
    - TSLA → $200  
    - GOOGL → $250
- Validation:
  - Prevent buying without enough cash  
  - Prevent selling without enough shares

### **Reporting**
- **Account summary**: cash, total value, profit/loss  
- **Holdings report**: symbol + quantity  
- **Transaction history**:
  - deposits  
  - withdrawals  
  - buys  
  - sells  

### **Error Handling**
- Raises exceptions for:
  - insufficient funds
  - insufficient shares
  - invalid operations

---

## 🧱 Screenshots

1. Accounts Opening and Statement
   
![accounts_opening_&_statement](https://github.com/satyamnag/engineering_crew/blob/7e4a2d0dc9f579797de13e3d7125495ec281d8ec/assets/Account%20Opening%20and%20Status.png)


2. Cash Deposit & Withdrawal

![cash_deposit_&_withdrawal](https://github.com/satyamnag/engineering_crew/blob/7e4a2d0dc9f579797de13e3d7125495ec281d8ec/assets/Deposit%20%26%20Withdraw%20Cash%2C%20Buy%20%26%20Sell%20Shares.png)


3. Account Holdings & Transactions

![account_holdings_&_transactions](https://github.com/satyamnag/engineering_crew/blob/7e4a2d0dc9f579797de13e3d7125495ec281d8ec/assets/Holdings%20%26%20Transactions.png)

