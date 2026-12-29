// Domain layer: money, errors and the account class hierarchy.
#pragma once
#include <memory>
#include <stdexcept>
#include <string>

// Money is stored as whole paise so that no rounding error can creep in.
using Paise = long long;
const Paise MAX_AMOUNT = 999999999999LL;   // largest value of NUMBER(12,2)

// An error whose message is safe to show to the user.
class BankError : public std::runtime_error {
public:
    using std::runtime_error::runtime_error;
};

// Rules of an account type, read from the account_types table.
struct Limits {
    Paise min_balance;
    Paise overdraft;
};

// Abstract base class. The balance can only change through deposit() and withdraw().
class Account {
    long long acc_no_;
    Paise balance_;

    static void requirePositive(Paise amount) {
        if (amount <= 0 || amount > MAX_AMOUNT)
            throw BankError("Enter a valid amount greater than zero.");
    }

protected:
    Account(long long acc_no, Paise balance) : acc_no_(acc_no), balance_(balance) {}

public:
    virtual ~Account() = default;

    long long number() const { return acc_no_; }
    Paise balance() const { return balance_; }

    virtual std::string type() const = 0;
    // The lowest balance this kind of account may reach.
    virtual Paise lowestAllowed() const = 0;

    void deposit(Paise amount) {
        requirePositive(amount);
        if (amount > MAX_AMOUNT - balance_)
            throw BankError("Balance would exceed the maximum allowed.");
        balance_ += amount;
    }

    void withdraw(Paise amount) {
        requirePositive(amount);
        if (balance_ - amount < lowestAllowed())   // polymorphic call
            throw BankError(denialReason());
        balance_ -= amount;
    }

protected:
    virtual std::string denialReason() const = 0;
};

class SavingsAccount : public Account {
    Paise min_balance_;

public:
    SavingsAccount(long long acc_no, Paise balance, Paise min_balance)
        : Account(acc_no, balance), min_balance_(min_balance) {}

    std::string type() const override { return "SAVINGS"; }
    Paise lowestAllowed() const override { return min_balance_; }

protected:
    std::string denialReason() const override {
        return "Denied: the minimum balance of Rs " + std::to_string(min_balance_ / 100) +
               " must be maintained.";
    }
};

class CurrentAccount : public Account {
    Paise overdraft_;

public:
    CurrentAccount(long long acc_no, Paise balance, Paise overdraft)
        : Account(acc_no, balance), overdraft_(overdraft) {}

    std::string type() const override { return "CURRENT"; }
    Paise lowestAllowed() const override { return -overdraft_; }

protected:
    std::string denialReason() const override {
        return "Denied: the overdraft limit of Rs " + std::to_string(overdraft_ / 100) +
               " would be exceeded.";
    }
};

// Factory: the only place that maps a type name to a class.
inline std::unique_ptr<Account> makeAccount(const std::string& type, long long acc_no,
                                            Paise balance, const Limits& limits) {
    if (type == "SAVINGS")
        return std::make_unique<SavingsAccount>(acc_no, balance, limits.min_balance);
    if (type == "CURRENT")
        return std::make_unique<CurrentAccount>(acc_no, balance, limits.overdraft);
    throw BankError("Unknown account type.");
}
