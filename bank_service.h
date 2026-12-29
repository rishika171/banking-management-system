// Business operations. Each one is a single database transaction.
#pragma once
#include <memory>
#include <string>
#include <utility>
#include <vector>
#include "repository.h"

// RAII guard: rolls back unless commit() is reached.
class Transaction {
    Repository& repo_;
    bool done_ = false;

public:
    explicit Transaction(Repository& repo) : repo_(repo) {}
    ~Transaction() { if (!done_) repo_.rollback(); }
    Transaction(const Transaction&) = delete;
    Transaction& operator=(const Transaction&) = delete;
    void commit() { repo_.commit(); done_ = true; }
};

class BankService {
    std::unique_ptr<Repository> repo_;

    // Loads an account owned by the user as the correct subclass.
    std::unique_ptr<Account> load(long long acc_no, long long user_id, bool lock) {
        AccountRecord record;
        if (!repo_->findAccount(acc_no, user_id, lock, record))
            throw BankError("No such account under your login.");
        return makeAccount(record.type, acc_no, record.balance, repo_->limitsFor(record.type));
    }

    void save(const Account& account, const std::string& kind, Paise amount) {
        repo_->updateBalance(account.number(), account.balance());
        repo_->insertTransaction(account.number(), kind, amount, account.balance());
    }

public:
    explicit BankService(std::unique_ptr<Repository> repo) : repo_(std::move(repo)) {}

    void registerUser(const std::string& name, const std::string& email,
                      const std::string& salt, const std::string& hash) {
        if (name.empty() || name.size() > 100 || email.empty() || email.size() > 254)
            throw BankError("Name or e-mail is empty or too long.");
        Transaction tx(*repo_);
        UserRecord existing;
        if (repo_->findUser(email, existing))
            throw BankError("That e-mail is already registered.");
        repo_->insertUser(name, email, salt, hash);
        tx.commit();
    }

    UserRecord findUser(const std::string& email) {
        Transaction tx(*repo_);
        UserRecord user;
        if (!repo_->findUser(email, user))
            throw BankError("Incorrect e-mail or password.");
        tx.commit();
        return user;
    }

    void openAccount(long long user_id, long long acc_no, const std::string& type,
                     Paise initial) {
        if (acc_no <= 0 || acc_no > 9999999999LL)
            throw BankError("Account number must be 1 to 10 digits.");
        if (initial < 0 || initial > MAX_AMOUNT)
            throw BankError("Enter a valid initial deposit.");
        Transaction tx(*repo_);
        auto account = makeAccount(type, acc_no, initial, repo_->limitsFor(type));
        if (initial < account->lowestAllowed())
            throw BankError("The initial deposit is below the minimum balance.");
        repo_->insertAccount(acc_no, user_id, account->type(), account->balance());
        if (initial > 0)
            repo_->insertTransaction(acc_no, "OPENING", initial, initial);
        tx.commit();
    }

    Paise deposit(long long user_id, long long acc_no, Paise amount) {
        Transaction tx(*repo_);
        auto account = load(acc_no, user_id, true);
        account->deposit(amount);
        save(*account, "DEPOSIT", amount);
        tx.commit();
        return account->balance();
    }

    Paise withdraw(long long user_id, long long acc_no, Paise amount) {
        Transaction tx(*repo_);
        auto account = load(acc_no, user_id, true);
        account->withdraw(amount);
        save(*account, "WITHDRAWAL", amount);
        tx.commit();
        return account->balance();
    }

    Paise balance(long long user_id, long long acc_no) {
        Transaction tx(*repo_);
        Paise result = load(acc_no, user_id, false)->balance();
        tx.commit();
        return result;
    }

    std::vector<TransactionRecord> history(long long user_id, long long acc_no) {
        Transaction tx(*repo_);
        load(acc_no, user_id, false);              // ownership check
        auto rows = repo_->history(acc_no);
        tx.commit();
        return rows;
    }
};
