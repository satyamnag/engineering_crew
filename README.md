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

1.
2.
3.