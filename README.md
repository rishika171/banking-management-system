# Banking Management System

A desktop banking application with a Python (Tkinter) interface, a C++ backend and an Oracle database. It was built to apply object-oriented programming and DBMS concepts.

## Features

- Open savings and current accounts
- Deposit and withdraw money
- Check account balances
- Sidebar-based interface with in-page success and error messages
- Link to the Reserve Bank of India website for banking guidelines

## Tech Stack

| Layer | Technology |
|---|---|
| Interface | Python, Tkinter |
| Bridge | `ctypes` |
| Backend | C++ (compiled as a Windows DLL), ODBC |
| Database | Oracle |

## Project Structure

```
banking-management-system/
├── mainpage.py    # User interface
├── banking.cpp    # Backend logic and database access
├── schema.sql     # Database tables
└── README.md
```

## Getting Started

### Prerequisites

- Windows
- Python 3 with Tkinter
- A C++ compiler such as MinGW-w64
- Oracle Database (12c or later) with its ODBC driver

Python, the compiled DLL and the ODBC driver must all be the same architecture (normally 64-bit).

### 1. Clone the repository

```bash
git clone https://github.com/rishika171/banking-management-system.git
cd banking-management-system
```

### 2. Set up the database

Run the following in Oracle:

```sql
CREATE TABLE accounts (
    acc_no    NUMBER PRIMARY KEY,
    name      VARCHAR2(100),
    acc_type  VARCHAR2(20),
    balance   NUMBER(12,2),
    limit_amt NUMBER(12,2)
);

CREATE TABLE transactions (
    trans_id   NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    acc_no     NUMBER REFERENCES accounts(acc_no),
    trans_type VARCHAR2(20),
    amount     NUMBER(12,2),
    trans_date DATE DEFAULT SYSDATE
);
```

### 3. Configure the connection

Create an ODBC data source named `BankDB`. Then set the database username and password in the `connect_db` function in `banking.cpp` to match your setup.

### 4. Build the backend

```bash
g++ -shared -static -o banking_backend.dll banking.cpp -lodbc32
```

### 5. Run the application

In `mainpage.py`, set the path passed to `ctypes.CDLL` to the location of your `banking_backend.dll`. Then run:

```bash
python mainpage.py
```

The terminal shows `DB connected: 1` when the database connection succeeds.

## Current Limitations

- Registration and login are interface placeholders. No user data is stored or verified.
- Minimum balance and overdraft rules are not enforced on withdrawals.
- Database errors are not reported to the interface, so a failed operation can appear successful.
- SQL queries are built from raw input, which allows SQL injection.
- Database credentials are stored in the source code.

This is an academic project and is not intended for handling real financial data.

## Future Improvements

- Enforce withdrawal limits in the database update
- Use parameterised queries
- Return success or failure from every backend function
- Add real user authentication with hashed passwords
- Show transaction history in the interface
