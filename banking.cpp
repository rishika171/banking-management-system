// C interface of the DLL, called from Python through ctypes.
// Every function returns 1 on success and 0 on failure (see last_error).
// No C++ exception is allowed to cross this boundary.
#include <cstdio>
#include <memory>
#include <string>
#include "bank_service.h"

#ifdef BANK_TEST
#include "tests/memory_repository.h"
#else
#include "oracle_repository.h"
#endif

#ifdef _WIN32
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C"
#endif

namespace {

std::unique_ptr<BankService> service;
std::string error_message;

template <typename Action>
int guarded(Action action) {
    try {
        if (!service) throw BankError("Not connected to the database.");
        action(*service);
        return 1;
    } catch (const std::exception& e) {
        error_message = e.what();
    } catch (...) {
        error_message = "Unknown error.";
    }
    return 0;
}

void copy(const std::string& source, char* target, int size) {
    if (static_cast<int>(source.size()) >= size) throw BankError("Result is too large.");
    std::snprintf(target, size, "%s", source.c_str());
}

}  // namespace

API const char* last_error() { return error_message.c_str(); }

API int connect_db(const char* dsn, const char* user, const char* password) {
    try {
#ifdef BANK_TEST
        (void)dsn; (void)user; (void)password;
        service = std::make_unique<BankService>(std::make_unique<MemoryRepository>());
#else
        service = std::make_unique<BankService>(makeOracleRepository(dsn, user, password));
#endif
        return 1;
    } catch (const std::exception& e) {
        error_message = e.what();
        return 0;
    }
}

API void disconnect_db() { service.reset(); }

API int register_user(const char* name, const char* email, const char* salt, const char* hash) {
    return guarded([&](BankService& bank) { bank.registerUser(name, email, salt, hash); });
}

API int find_user(const char* email, long long* user_id, char* salt, char* hash, int size) {
    return guarded([&](BankService& bank) {
        UserRecord user = bank.findUser(email);
        *user_id = user.id;
        copy(user.salt, salt, size);
        copy(user.password_hash, hash, size);
    });
}

API int open_account(long long user_id, long long acc_no, const char* type, long long initial) {
    return guarded([&](BankService& bank) { bank.openAccount(user_id, acc_no, type, initial); });
}

API int deposit(long long user_id, long long acc_no, long long amount, long long* balance) {
    return guarded([&](BankService& bank) { *balance = bank.deposit(user_id, acc_no, amount); });
}

API int withdraw(long long user_id, long long acc_no, long long amount, long long* balance) {
    return guarded([&](BankService& bank) { *balance = bank.withdraw(user_id, acc_no, amount); });
}

API int get_balance(long long user_id, long long acc_no, long long* balance) {
    return guarded([&](BankService& bank) { *balance = bank.balance(user_id, acc_no); });
}

// One line per transaction: date|type|amount|balance_after (amounts in paise).
API int get_history(long long user_id, long long acc_no, char* out, int size) {
    return guarded([&](BankService& bank) {
        std::string result;
        for (const auto& row : bank.history(user_id, acc_no))
            result += row.date + "|" + row.type + "|" + std::to_string(row.amount) + "|" +
                      std::to_string(row.balance_after) + "\n";
        copy(result, out, size);
    });
}
