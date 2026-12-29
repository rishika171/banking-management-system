// Data access interface. The service depends on this, not on Oracle.
#pragma once
#include <string>
#include <vector>
#include "account.h"

struct UserRecord {
    long long id;
    std::string salt;
    std::string password_hash;
};

struct AccountRecord {
    std::string type;
    Paise balance;
};

struct TransactionRecord {
    std::string date;
    std::string type;
    Paise amount;
    Paise balance_after;
};

class Repository {
public:
    virtual ~Repository() = default;

    virtual void commit() = 0;
    virtual void rollback() noexcept = 0;

    virtual void insertUser(const std::string& name, const std::string& email,
                            const std::string& salt, const std::string& hash) = 0;
    virtual bool findUser(const std::string& email, UserRecord& out) = 0;

    virtual Limits limitsFor(const std::string& type) = 0;
    virtual void insertAccount(long long acc_no, long long user_id,
                               const std::string& type, Paise balance) = 0;
    // Returns false unless the account exists AND belongs to user_id.
    // With lock = true the row stays locked until commit or rollback.
    virtual bool findAccount(long long acc_no, long long user_id, bool lock,
                             AccountRecord& out) = 0;
    virtual void updateBalance(long long acc_no, Paise balance) = 0;

    virtual void insertTransaction(long long acc_no, const std::string& type,
                                   Paise amount, Paise balance_after) = 0;
    virtual std::vector<TransactionRecord> history(long long acc_no) = 0;
};
