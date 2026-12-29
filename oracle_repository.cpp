#ifdef _WIN32
#include <windows.h>
#endif
#include <sql.h>
#include <sqlext.h>
#include <cstdlib>
#include <string>
#include <vector>
#include "oracle_repository.h"

namespace {

bool ok(SQLRETURN rc) { return rc == SQL_SUCCESS || rc == SQL_SUCCESS_WITH_INFO; }

SQLCHAR* text(const std::string& s) {
    return reinterpret_cast<SQLCHAR*>(const_cast<char*>(s.c_str()));
}

// Turns an ODBC failure into a BankError.
[[noreturn]] void fail(SQLSMALLINT kind, SQLHANDLE handle) {
    SQLCHAR state[6] = {0}, message[512] = {0};
    SQLINTEGER native = 0;
    SQLSMALLINT length = 0;
    SQLGetDiagRec(kind, handle, 1, state, &native, message, sizeof(message), &length);
    if (native == 1) throw BankError("That account number or e-mail already exists.");
    throw BankError(std::string("Database error: ") + reinterpret_cast<char*>(message));
}

// Owns the environment and connection handles; frees them automatically.
class Connection {
    SQLHENV env_ = SQL_NULL_HANDLE;
    SQLHDBC dbc_ = SQL_NULL_HANDLE;
    bool connected_ = false;

    void close() noexcept {
        if (connected_) {
            SQLEndTran(SQL_HANDLE_DBC, dbc_, SQL_ROLLBACK);
            SQLDisconnect(dbc_);
        }
        if (dbc_ != SQL_NULL_HANDLE) SQLFreeHandle(SQL_HANDLE_DBC, dbc_);
        if (env_ != SQL_NULL_HANDLE) SQLFreeHandle(SQL_HANDLE_ENV, env_);
    }

public:
    Connection(const std::string& dsn, const std::string& user, const std::string& password) {
        try {
            if (!ok(SQLAllocHandle(SQL_HANDLE_ENV, SQL_NULL_HANDLE, &env_)))
                throw BankError("Cannot start ODBC.");
            SQLSetEnvAttr(env_, SQL_ATTR_ODBC_VERSION, (void*)SQL_OV_ODBC3, 0);
            if (!ok(SQLAllocHandle(SQL_HANDLE_DBC, env_, &dbc_)))
                fail(SQL_HANDLE_ENV, env_);
            if (!ok(SQLConnect(dbc_, text(dsn), SQL_NTS, text(user), SQL_NTS,
                               text(password), SQL_NTS)))
                fail(SQL_HANDLE_DBC, dbc_);
            connected_ = true;
            // Autocommit off: changes are saved only by an explicit commit.
            if (!ok(SQLSetConnectAttr(dbc_, SQL_ATTR_AUTOCOMMIT,
                                      (void*)SQL_AUTOCOMMIT_OFF, 0)))
                fail(SQL_HANDLE_DBC, dbc_);
        } catch (...) {
            close();   // the destructor does not run if the constructor throws
            throw;
        }
    }
    ~Connection() { close(); }
    Connection(const Connection&) = delete;
    Connection& operator=(const Connection&) = delete;
    SQLHDBC get() const { return dbc_; }
};

// A prepared statement with bound parameters (so no SQL injection).
class Statement {
    SQLHSTMT stmt_ = SQL_NULL_HANDLE;
    std::vector<std::string> params_;

public:
    Statement(const Connection& db, const std::string& sql, std::vector<std::string> params = {})
        : params_(std::move(params)) {
        if (!ok(SQLAllocHandle(SQL_HANDLE_STMT, db.get(), &stmt_)))
            fail(SQL_HANDLE_DBC, db.get());
        try {
            if (!ok(SQLPrepare(stmt_, text(sql), SQL_NTS))) fail(SQL_HANDLE_STMT, stmt_);
            for (size_t i = 0; i < params_.size(); ++i) {
                SQLULEN size = params_[i].empty() ? 1 : params_[i].size();
                if (!ok(SQLBindParameter(stmt_, static_cast<SQLUSMALLINT>(i + 1),
                                         SQL_PARAM_INPUT, SQL_C_CHAR, SQL_VARCHAR, size, 0,
                                         text(params_[i]), 0, NULL)))
                    fail(SQL_HANDLE_STMT, stmt_);
            }
            SQLRETURN rc = SQLExecute(stmt_);
            if (!ok(rc) && rc != SQL_NO_DATA) fail(SQL_HANDLE_STMT, stmt_);
        } catch (...) {
            SQLFreeHandle(SQL_HANDLE_STMT, stmt_);
            throw;
        }
    }
    ~Statement() { SQLFreeHandle(SQL_HANDLE_STMT, stmt_); }
    Statement(const Statement&) = delete;
    Statement& operator=(const Statement&) = delete;

    bool next() {
        SQLRETURN rc = SQLFetch(stmt_);
        if (rc == SQL_NO_DATA) return false;
        if (!ok(rc)) fail(SQL_HANDLE_STMT, stmt_);
        return true;
    }

    std::string column(int index) {
        char buffer[512] = {0};
        SQLLEN length = 0;
        if (!ok(SQLGetData(stmt_, static_cast<SQLUSMALLINT>(index), SQL_C_CHAR, buffer,
                           sizeof(buffer), &length)))
            fail(SQL_HANDLE_STMT, stmt_);
        return length == SQL_NULL_DATA ? "" : buffer;
    }

    long long number(int index) { return std::atoll(column(index).c_str()); }
};

std::string str(long long value) { return std::to_string(value); }

// Amounts travel as paise; the database stores rupees as NUMBER(12,2).
class OracleRepository : public Repository {
    Connection db_;

public:
    OracleRepository(const std::string& dsn, const std::string& user, const std::string& password)
        : db_(dsn, user, password) {}

    void commit() override {
        if (!ok(SQLEndTran(SQL_HANDLE_DBC, db_.get(), SQL_COMMIT)))
            fail(SQL_HANDLE_DBC, db_.get());
    }
    void rollback() noexcept override { SQLEndTran(SQL_HANDLE_DBC, db_.get(), SQL_ROLLBACK); }

    void insertUser(const std::string& name, const std::string& email,
                    const std::string& salt, const std::string& hash) override {
        Statement(db_, "INSERT INTO users (full_name, email, password_salt, password_hash) "
                       "VALUES (?, ?, ?, ?)", {name, email, salt, hash});
    }

    bool findUser(const std::string& email, UserRecord& out) override {
        Statement s(db_, "SELECT user_id, password_salt, password_hash FROM users "
                         "WHERE email = ?", {email});
        if (!s.next()) return false;
        out.id = s.number(1);
        out.salt = s.column(2);
        out.password_hash = s.column(3);
        return true;
    }

    Limits limitsFor(const std::string& type) override {
        Statement s(db_, "SELECT min_balance * 100, overdraft_limit * 100 FROM account_types "
                         "WHERE acc_type = ?", {type});
        if (!s.next()) throw BankError("Account type is not set up in the database.");
        Paise min_balance = s.number(1);
        Paise overdraft = s.number(2);
        return {min_balance, overdraft};
    }

    void insertAccount(long long acc_no, long long user_id, const std::string& type,
                       Paise balance) override {
        Statement(db_, "INSERT INTO accounts (acc_no, user_id, acc_type, balance) "
                       "VALUES (?, ?, ?, TO_NUMBER(?) / 100)",
                  {str(acc_no), str(user_id), type, str(balance)});
    }

    bool findAccount(long long acc_no, long long user_id, bool lock,
                     AccountRecord& out) override {
        std::string sql = "SELECT acc_type, balance * 100 FROM accounts "
                          "WHERE acc_no = ? AND user_id = ?";
        if (lock) sql += " FOR UPDATE";
        Statement s(db_, sql, {str(acc_no), str(user_id)});
        if (!s.next()) return false;
        out.type = s.column(1);
        out.balance = s.number(2);
        return true;
    }

    void updateBalance(long long acc_no, Paise balance) override {
        Statement(db_, "UPDATE accounts SET balance = TO_NUMBER(?) / 100 WHERE acc_no = ?",
                  {str(balance), str(acc_no)});
    }

    void insertTransaction(long long acc_no, const std::string& type, Paise amount,
                           Paise balance_after) override {
        Statement(db_, "INSERT INTO transactions (acc_no, trans_type, amount, balance_after) "
                       "VALUES (?, ?, TO_NUMBER(?) / 100, TO_NUMBER(?) / 100)",
                  {str(acc_no), type, str(amount), str(balance_after)});
    }

    std::vector<TransactionRecord> history(long long acc_no) override {
        Statement s(db_, "SELECT TO_CHAR(trans_date, 'DD-MM-YYYY HH24:MI'), trans_type, "
                         "amount * 100, balance_after * 100 FROM transactions "
                         "WHERE acc_no = ? ORDER BY trans_id DESC FETCH FIRST 20 ROWS ONLY",
                    {str(acc_no)});
        std::vector<TransactionRecord> rows;
        while (s.next()) {
            TransactionRecord row;
            row.date = s.column(1);
            row.type = s.column(2);
            row.amount = s.number(3);
            row.balance_after = s.number(4);
            rows.push_back(row);
        }
        return rows;
    }
};

}  // namespace

std::unique_ptr<Repository> makeOracleRepository(const std::string& dsn, const std::string& user,
                                                 const std::string& password) {
    return std::make_unique<OracleRepository>(dsn, user, password);
}
