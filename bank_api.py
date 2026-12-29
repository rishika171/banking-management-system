"""Bridge between the interface and the C++ backend: validation, hashing, ctypes."""
import ctypes
import hashlib
import hmac
import os
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path

MAX_PAISE = 999_999_999_999
ITERATIONS = 200_000
_ll = ctypes.c_longlong
_llp = ctypes.POINTER(ctypes.c_longlong)
_str = ctypes.c_char_p


class BankError(ValueError):
    """An error whose message can be shown to the user."""


def parse_amount(value, allow_zero=False):
    """Rupees as typed -> whole paise."""
    value = value.strip()
    try:
        if not re.fullmatch(r"\d+(\.\d{1,2})?", value, re.ASCII):
            raise InvalidOperation
        paise = int(Decimal(value) * 100)
    except InvalidOperation:
        raise BankError("Enter an amount such as 1500 or 1500.50.") from None
    if paise > MAX_PAISE or (paise == 0 and not allow_zero):
        raise BankError("Enter a valid amount greater than zero.")
    return paise


def parse_account_number(value):
    value = value.strip()
    if not re.fullmatch(r"\d{1,10}", value, re.ASCII) or int(value) == 0:
        raise BankError("Account number must be 1 to 10 digits.")
    return int(value)


def rupees(paise):
    sign = "-" if paise < 0 else ""
    return f"{sign}Rs {abs(paise) // 100:,}.{abs(paise) % 100:02d}"


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt),
                               ITERATIONS).hex()


class Bank:
    def __init__(self, library=None):
        path = library or os.environ.get("BANK_DLL") or Path(__file__).with_name("banking_backend.dll")
        self.lib = ctypes.CDLL(str(path))
        self.user_id = None
        signatures = {
            "connect_db": [_str, _str, _str],
            "register_user": [_str, _str, _str, _str],
            "find_user": [_str, _llp, _str, _str, ctypes.c_int],
            "open_account": [_ll, _ll, _str, _ll],
            "deposit": [_ll, _ll, _ll, _llp],
            "withdraw": [_ll, _ll, _ll, _llp],
            "get_balance": [_ll, _ll, _llp],
            "get_history": [_ll, _ll, _str, ctypes.c_int],
        }
        for name, argtypes in signatures.items():
            function = getattr(self.lib, name)
            function.argtypes = argtypes
            function.restype = ctypes.c_int
        self.lib.last_error.restype = _str
        self.lib.disconnect_db.restype = None

    def _call(self, name, *args):
        if not getattr(self.lib, name)(*args):
            raise BankError(self.lib.last_error().decode(errors="replace"))

    def connect(self):
        """Credentials come from environment variables, never from the source code."""
        user = os.environ.get("BANK_DB_USER")
        password = os.environ.get("BANK_DB_PASSWORD")
        if not user or not password:
            raise BankError("Set the BANK_DB_USER and BANK_DB_PASSWORD environment variables.")
        dsn = os.environ.get("BANK_DB_DSN", "BankDB")
        self._call("connect_db", dsn.encode(), user.encode(), password.encode())

    def close(self):
        self.lib.disconnect_db()

    # ----- users -----
    def register(self, name, email, password):
        name, email = name.strip(), email.strip().lower()
        if not name or not email or not password:
            raise BankError("Please fill in every field.")
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise BankError("Enter a valid e-mail address.")
        if len(password) < 8:
            raise BankError("Password must have at least 8 characters.")
        salt = os.urandom(16).hex()
        self._call("register_user", name.encode(), email.encode(), salt.encode(),
                   hash_password(password, salt).encode())

    def login(self, email, password):
        if not email.strip() or not password:
            raise BankError("Please fill all details correctly!")
        user_id = _ll()
        salt, stored = ctypes.create_string_buffer(128), ctypes.create_string_buffer(128)
        self._call("find_user", email.strip().lower().encode(), ctypes.byref(user_id),
                   salt, stored, 128)
        if not hmac.compare_digest(hash_password(password, salt.value.decode()),
                                   stored.value.decode()):
            raise BankError("Incorrect e-mail or password.")
        self.user_id = user_id.value

    def logout(self):
        self.user_id = None

    def _user(self):
        if self.user_id is None:
            raise BankError("Please log in first.")
        return self.user_id

    # ----- accounts -----
    def open_account(self, acc_type, acc_no, amount):
        number = parse_account_number(acc_no)
        self._call("open_account", self._user(), number, acc_type.encode(),
                   parse_amount(amount, allow_zero=True))
        return number

    def deposit(self, acc_no, amount):
        return self._move("deposit", acc_no, amount)

    def withdraw(self, acc_no, amount):
        return self._move("withdraw", acc_no, amount)

    def _move(self, operation, acc_no, amount):
        balance = _ll()
        self._call(operation, self._user(), parse_account_number(acc_no),
                   parse_amount(amount), ctypes.byref(balance))
        return balance.value

    def balance(self, acc_no):
        balance = _ll()
        self._call("get_balance", self._user(), parse_account_number(acc_no),
                   ctypes.byref(balance))
        return balance.value

    def history(self, acc_no):
        buffer = ctypes.create_string_buffer(8192)
        self._call("get_history", self._user(), parse_account_number(acc_no), buffer, 8192)
        rows = []
        for line in buffer.value.decode().splitlines():
            date, kind, amount, after = line.split("|")
            rows.append((date, kind, rupees(int(amount)), rupees(int(after))))
        return rows
