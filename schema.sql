-- Oracle 12c or later. Run once, e.g. in SQL Developer or SQL*Plus.
-- If you created the OLD tables earlier, remove them first (this deletes their data):
--   DROP TABLE transactions;
--   DROP TABLE accounts;

CREATE TABLE users (
    user_id       NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name     VARCHAR2(100) NOT NULL,
    email         VARCHAR2(254) NOT NULL UNIQUE,
    password_salt VARCHAR2(32)  NOT NULL,
    password_hash VARCHAR2(64)  NOT NULL,
    created_at    TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL
);

-- Rules live in one place instead of being repeated on every account (3NF).
CREATE TABLE account_types (
    acc_type        VARCHAR2(10) PRIMARY KEY,
    min_balance     NUMBER(12,2) NOT NULL CHECK (min_balance >= 0),
    overdraft_limit NUMBER(12,2) NOT NULL CHECK (overdraft_limit >= 0)
);

INSERT INTO account_types VALUES ('SAVINGS', 500, 0);
INSERT INTO account_types VALUES ('CURRENT', 0, 10000);

CREATE TABLE accounts (
    acc_no    NUMBER(10) PRIMARY KEY CHECK (acc_no > 0),
    user_id   NUMBER NOT NULL REFERENCES users(user_id),
    acc_type  VARCHAR2(10) NOT NULL REFERENCES account_types(acc_type),
    balance   NUMBER(12,2) NOT NULL,
    opened_at TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL
);

CREATE TABLE transactions (
    trans_id      NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    acc_no        NUMBER(10) NOT NULL REFERENCES accounts(acc_no),
    trans_type    VARCHAR2(10) NOT NULL
                  CHECK (trans_type IN ('OPENING', 'DEPOSIT', 'WITHDRAWAL')),
    amount        NUMBER(12,2) NOT NULL CHECK (amount > 0),
    balance_after NUMBER(12,2) NOT NULL,
    trans_date    TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL
);

CREATE INDEX idx_accounts_user ON accounts(user_id);
CREATE INDEX idx_transactions_acc ON transactions(acc_no, trans_id);

-- Safety net: the database itself refuses a balance below the allowed limit.
CREATE OR REPLACE TRIGGER trg_balance_limit
BEFORE INSERT OR UPDATE OF balance, acc_type ON accounts
FOR EACH ROW
DECLARE
    v_lowest NUMBER;
BEGIN
    SELECT min_balance - overdraft_limit INTO v_lowest
    FROM account_types WHERE acc_type = :NEW.acc_type;

    IF :NEW.balance < v_lowest THEN
        RAISE_APPLICATION_ERROR(-20001, 'Balance is below the limit for this account type.');
    END IF;
END;
/

-- The transaction history is an audit trail: no edits, no deletes.
CREATE OR REPLACE TRIGGER trg_transactions_readonly
BEFORE UPDATE OR DELETE ON transactions
BEGIN
    RAISE_APPLICATION_ERROR(-20002, 'Transaction records cannot be changed.');
END;
/

-- Reporting view (handy for demonstrating joins and aggregates).
CREATE OR REPLACE VIEW account_summary AS
SELECT a.acc_no, u.full_name, a.acc_type, a.balance, COUNT(t.trans_id) AS transaction_count
FROM accounts a
JOIN users u ON u.user_id = a.user_id
LEFT JOIN transactions t ON t.acc_no = a.acc_no
GROUP BY a.acc_no, u.full_name, a.acc_type, a.balance;

COMMIT;
