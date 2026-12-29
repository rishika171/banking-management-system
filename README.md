# Banking Management System

A desktop banking application with a Python (Tkinter) interface, a C++ backend and an Oracle database. It was built to apply object-oriented programming and DBMS concepts.

## Features

- User registration and login with salted, hashed passwords
- Savings and current accounts, visible only to their owner
- Deposits, withdrawals, balance check and transaction history
- Minimum balance (savings) and overdraft limit (current) enforced

## Architecture

```
mainpage.py  (Tkinter screens)
bank_api.py  (validation, password hashing, ctypes)
    |
banking.cpp             C interface of the DLL
bank_service.h          business operations, one DB transaction each
account.h               Account class hierarchy
repository.h            abstract data access
oracle_repository.cpp   Oracle implementation (ODBC)
    |
schema.sql   (tables, constraints, triggers, view)
```

## OOP Concepts

| Concept | Where |
|---|---|
| Abstraction | `Account` and `Repository` are abstract classes |
| Encapsulation | Balance is private; it changes only through `deposit` and `withdraw` |
| Inheritance | `SavingsAccount` and `CurrentAccount` derive from `Account` |
| Polymorphism | `withdraw` calls the virtual `lowestAllowed()` |
| Factory pattern | `makeAccount` |
| RAII | `Connection`, `Statement` and `Transaction` release resources automatically |
| Dependency inversion | `BankService` depends on `Repository`, so tests use an in-memory one |

## DBMS Concepts

| Concept | Where |
|---|---|
| Keys and constraints | Primary, foreign, unique, check and not-null constraints |
| Normalisation (3NF) | Account rules are kept in `account_types` |
| ACID transactions | Balance update and history record commit or roll back together |
| Concurrency control | `SELECT ... FOR UPDATE` locks the account row |
| Triggers | Balance limit safety net; read-only transaction history |
| Index and view | `idx_transactions_acc`, `account_summary` |

## Getting Started

### Prerequisites

- Windows
- Python 3 with Tkinter
- A C++17 compiler such as MinGW-w64
- Oracle Database (12c or later) with its ODBC driver

Python, the compiled DLL and the ODBC driver must all be the same architecture (normally 64-bit).

### 1. Set up the database

Run `schema.sql` in SQL Developer or SQL*Plus. If you have the tables from an earlier version, drop them first (see the comment at the top of the file).

### 2. Create the ODBC data source

Create a data source named `BankDB` that points to your database.

### 3. Build the backend

```bash
g++ -std=c++17 -shared -static -o banking_backend.dll banking.cpp oracle_repository.cpp -lodbc32
```

### 4. Run the application

Set the database login in the same PowerShell window, then start the app:

```powershell
$env:BANK_DB_USER = "your_user"
$env:BANK_DB_PASSWORD = "your_password"
python mainpage.py
```

Set `BANK_DB_DSN` too if your data source has a different name.

## Tests

These run without Oracle, using an in-memory repository.

```bash
g++ -std=c++17 tests/test_bank.cpp -o test_bank
./test_bank

g++ -std=c++17 -shared -static -DBANK_TEST banking.cpp -o bank_test.dll
python tests/test_api.py ./bank_test.dll
```

## Limitations

- This is a desktop client that connects to the database directly. A real bank would put a server between them.
- There is no password reset, account closure or fund transfer between accounts.

This is an academic project and is not intended for handling real financial data.
