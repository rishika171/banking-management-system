CREATE TABLE accounts (acc_no PRIMARY KEY, name VARCHAR2(100), acc_type VARCHAR2(20), balance NUMBER(12,2), limit_amt NUMBER(12,2));
CREATE TABLE transactions (trans_id NUMBER PRIMARY KEY, acc_no NUMBER REFERENCES accounts(acc_no), trans_type VARCHAR2(20), amount NUMBER(12,2), trans_date DATE DEFAULT SYSDATE);
