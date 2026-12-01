
#include <iostream>
#include <string>
#include <unordered_map>
#undef UNICODE
#undef _UNICODE
#include <windows.h>
#include <sql.h>
#include <sqlext.h>
#include <cstdio>
SQLHENV henv;
SQLHDBC hdbc;
SQLHSTMT hstmt;
using namespace std;
class BankAccount{
    protected:
        int acc_no;
        double balance;
        string cust_name;
        string acc_type;
    public:
        BankAccount(string c_name,string type,int acc_number,double bal){
            cust_name=c_name;
            acc_type=type;
            acc_no=acc_number;
            balance=bal;

        }
        virtual ~BankAccount(){}
        void put_deposit(double amount){
            balance+=amount;
            cout<<"Deposit of Rs"<<amount<<"successful"<<endl;
        }
        void checkBal(){
            cout<<"Customer name:"<<cust_name<<"\n"
                <<"Account number:"<<acc_no<<"\n"
                <<"balance:"<<balance<<"\n";
        }
        double get_bal() const{
            return balance;
        }
        virtual double withdrawal(double amount)=0;
};
class SavingsAcc: public BankAccount{
    double min_bal;
    public:
        SavingsAcc(string name,int acc_num,double bal,double min=500.0) : BankAccount(name,"Savings",acc_num,bal),min_bal(min){}
        double withdrawal(double amount) override{
            if(balance-amount >= min_bal){
                balance-=amount;
                cout<<"Withdrawal successful \n";
            }else{
                cout<<"Denied: Minimum balance must be maintained \n";
            }
            return balance;
        }

};
class CurrentAcc: public BankAccount{
    protected:
        double overdraft;
    public:
        CurrentAcc(string name,int acc_num,double bal,double overdraft_amt=10000.0):BankAccount(name,"Current",acc_num,bal),overdraft(overdraft_amt){}
        double withdrawal(double amount) override{
            if(balance-amount >= overdraft){
                balance-=amount;
                cout<<"Withdrawal successful \n";
            }else{
                cout<<"Denied: Overdraft limit of Rs "<<overdraft<<"exceeded. \n";
            }
            return balance;
        }
};

extern "C"{
     __declspec(dllexport) int connect_db() {
        SQLAllocHandle(SQL_HANDLE_ENV , SQL_NULL_HANDLE, &henv);
        SQLSetEnvAttr(henv,SQL_ATTR_ODBC_VERSION,(void*)SQL_OV_ODBC3,0);
        SQLAllocHandle(SQL_HANDLE_DBC,henv,&hdbc);
        SQLRETURN retcode = SQLConnect(hdbc, (SQLCHAR*)"BankDB",SQL_NTS,(SQLCHAR*)"banking_admin",SQL_NTS,(SQLCHAR*)"admin123",SQL_NTS);
        if(retcode== SQL_SUCCESS || retcode == SQL_SUCCESS_WITH_INFO) {
            std::cout<<"C++ Backend: Connected to Oracle Database.\n";
            return 1;
        }
        std::cout<<"C++ Backend : Database Connection failed.\n";
        return 0;
    


    }
    __declspec(dllexport) void create_savings_acc(const char* name, int acc_no, double amt, double min_bal) {
        SQLAllocHandle(SQL_HANDLE_STMT, hdbc, &hstmt);
        char query[512];
        snprintf(query, sizeof(query), "INSERT INTO accounts (acc_no, name, acc_type, balance, limit_amt) VALUES (%d, '%s', 'SAVINGS', %.2f, %.2f)", acc_no, name, amt, min_bal);
        SQLExecDirect(hstmt, (SQLCHAR*)query, SQL_NTS);
        SQLFreeHandle(SQL_HANDLE_STMT, hstmt);
    }

    __declspec(dllexport) void create_current_acc(const char* name, int acc_no, double amt, double overdraft) {
        SQLAllocHandle(SQL_HANDLE_STMT, hdbc, &hstmt);
        char query[512];
        snprintf(query, sizeof(query), "INSERT INTO accounts (acc_no, name, acc_type, balance, limit_amt) VALUES (%d, '%s', 'CURRENT', %.2f, %.2f)", acc_no, name, amt, overdraft);
        SQLExecDirect(hstmt, (SQLCHAR*)query, SQL_NTS);
        SQLFreeHandle(SQL_HANDLE_STMT, hstmt);
    }

    __declspec(dllexport) double check_balance(int acc_no) {
        SQLAllocHandle(SQL_HANDLE_STMT, hdbc, &hstmt);
        char query[256];
        snprintf(query, sizeof(query), "SELECT balance FROM accounts WHERE acc_no = %d", acc_no);
        SQLExecDirect(hstmt, (SQLCHAR*)query, SQL_NTS);
        
        double balance = -1.0;
        if (SQLFetch(hstmt) == SQL_SUCCESS) {
            SQLGetData(hstmt, 1, SQL_C_DOUBLE, &balance, 0, NULL);
        }
        SQLFreeHandle(SQL_HANDLE_STMT, hstmt);
        return balance;
    }

    __declspec(dllexport) void process_deposit(int acc_no, double amount) {
        SQLAllocHandle(SQL_HANDLE_STMT, hdbc, &hstmt);
        char query[512];
        snprintf(query, sizeof(query), "UPDATE accounts SET balance = balance + %.2f WHERE acc_no = %d", amount, acc_no);
        SQLExecDirect(hstmt, (SQLCHAR*)query, SQL_NTS);
        snprintf(query, sizeof(query), "INSERT INTO transactions (acc_no, trans_type, amount) VALUES (%d, 'DEPOSIT', %.2f)", acc_no, amount);
        SQLExecDirect(hstmt, (SQLCHAR*)query, SQL_NTS);
        SQLFreeHandle(SQL_HANDLE_STMT, hstmt);
    }

    __declspec(dllexport) double process_withdrawal(int acc_no, double amount) {
        SQLAllocHandle(SQL_HANDLE_STMT, hdbc, &hstmt);
        char query[512];
        snprintf(query, sizeof(query), "UPDATE accounts SET balance = balance - %.2f WHERE acc_no = %d", amount, acc_no);
        SQLExecDirect(hstmt, (SQLCHAR*)query, SQL_NTS);
        snprintf(query, sizeof(query), "INSERT INTO transactions (acc_no, trans_type, amount) VALUES (%d, 'WITHDRAWAL', %.2f)", acc_no, amount);
        SQLExecDirect(hstmt, (SQLCHAR*)query, SQL_NTS);
        SQLFreeHandle(SQL_HANDLE_STMT, hstmt);
        return amount; 
    }
    
}

   

