from tkinter import *

import ctypes
import webbrowser
backend = ctypes.CDLL(r"E:\miniproject1\banking_backend.dll")
backend.connect_db.argtypes =[]
backend.connect_db.restype = ctypes.c_int
db_status = backend.connect_db()
print("DB connected:", db_status)
backend.create_savings_acc.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_double, ctypes.c_double]
backend.create_savings_acc.restype = None
backend.create_current_acc.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_double, ctypes.c_double]
backend.create_current_acc.restype = None
backend.process_withdrawal.argtypes = [ctypes.c_int, ctypes.c_double]
backend.process_withdrawal.restype = ctypes.c_double
backend.process_deposit.argtypes = [ctypes.c_int, ctypes.c_double]
backend.process_deposit.restype= None
backend.check_balance.argtypes = [ctypes.c_int]
backend.check_balance.restype = ctypes.c_double

navy="#0F172A"
navy_hover="#1E293B"
bg="#F1F5F9"
card="#FFFFFF"
text="#0F172A"
muted="#64748B"
border="#CBD5E1"
accent="#2563EB"
accent_hover='#1D4Ed8'
green='#15803D'
red='#b91c1c'
font="Segoe UI"
def make_button(parent,text,command):
    btn=Button(parent,text=text,command=command,bg=accent,fg="white",activebackground=accent_hover,activeforeground="white",relief="flat",bd=0,cursor="hand2",font=(font,11,"bold"),pady=8)
    btn.bind("<Enter>",lambda e:btn.config(bg=accent_hover))
    btn.bind("<Leave>",lambda e:btn.config(bg=accent))
    return btn
def make_link(parent,text,command):
    link=Label(parent,text=text,fg=accent,bg=parent["bg"],font=(font,10,"underline"),cursor="hand2")
    link.bind("<Button-1>",lambda e:command())
    return link
def make_field(parent,label,show=""):
    Label(parent,text=label,bg=card,fg=muted,font=(font,10)).pack(anchor="w")
    entry=Entry(parent,show=show,font=(font,12),relief="flat",bg=card,fg=text,highlightthickness=1,highlightbackground=border,highlightcolor=accent)
    entry.pack(fill="x",ipady=6,pady=(4,14))
    return entry
def set_status(label,text,ok=True):
    label.config(text=text,fg=green if ok else red)
def make_page(title,subtitle,fields,button_text,action):
    clear_content()
    Label(content,text=title,bg=bg,fg=text,font=(font,20,"bold")).pack(anchor="w")
    Label(content,text=subtitle,bg=bg,fg=muted,font=(font,11)).pack(anchor="w",pady=(2,18))
    box=Frame(content,bg=card,padx=28,pady=24,highlightthickness=1,highlightbackground=border)
    box.pack(fill="x")
    entries=[make_field(box,label,show) for label,show in fields]
    status = Label(box, text="", bg=card, font=(font, 10), wraplength=420, justify="left")

    def submit(event=None):
        try:
            message = action(*[entry.get() for entry in entries])
        except ValueError as error:
            text = str(error)
            if text.startswith(("invalid literal", "could not convert")):
                text = "Please enter valid numeric values."
            set_status(status, text, ok=False)
            return
        for entry in entries:
            entry.delete(0, END)
        set_status(status, message)

    make_button(box, button_text, submit).pack(fill="x", pady=(4, 10))
    status.pack(anchor="w")
    for entry in entries:
        entry.bind("<Return>", submit)
    entries[0].focus_set()
    return box


def clear_content():
    for widget in content.winfo_children():
        widget.destroy()


# ---------- Pages ----------
def show_register():
    def register(name, email, password):
        if name == "" or email == "" or password == "":
            raise ValueError("Please fill in every field.")
        return "Registration Successful!"

    box = make_page("Welcome", "Register here as a new user.",
                     [("Name", ""), ("E-mail ID", ""), ("Password", "*")],
                     "Register", register)
    row = Frame(box, bg=card)
    row.pack(anchor="w", pady=(8, 0))
    Label(row, text="Already a user?", bg=card, fg=muted, font=(font, 10)).pack(side="left")
    make_link(row, "Login here", show_login).pack(side="left", padx=4)

    footer = Frame(content, bg=bg)
    footer.pack(anchor="w", pady=(14, 0))
    Label(footer, text="Know the banking rules:", bg=bg, fg=muted,
          font=(font, 10)).pack(side="left")
    make_link(footer, "official gov guidelines",
              lambda: webbrowser.open("https://www.rbi.org.in/")).pack(side="left", padx=4)


def show_login():
    def login(email, password):
        if email == "" or password == "":
            raise ValueError("Please fill all details correctly!")
        return "Login Successful!"

    make_page("Login", "Sign in to your account.",
              [("Email / User ID", ""), ("Password", "*")], "Login", login)


ACCOUNT_FIELDS = [("Account Holder Name", ""), ("Assign Account Number", ""),
                  ("Initial Deposit Amount", "")]


def show_savings():
    def create(name, acc_no, amt):
        acc_no, amt = int(acc_no), float(amt)
        backend.create_savings_acc(name.encode("utf-8"), acc_no, amt, 500.0)
        return f"Savings Account {acc_no} Created Successfully"

    make_page("Savings Account", "Open a new savings account.", ACCOUNT_FIELDS,
              "Create Account", create)


def show_current():
    def create(name, acc_no, amt):
        acc_no, amt = int(acc_no), float(amt)
        backend.create_current_acc(name.encode("utf-8"), acc_no, amt, 10000.0)
        return f"Current Account {acc_no} Created Successfully"

    make_page("Current Account", "Open a new current account.", ACCOUNT_FIELDS,
              "Create Account", create)


def show_deposit():
    def deposit(acc_no, amt):
        acc_no, amt = int(acc_no), float(amt)
        backend.process_deposit(acc_no, amt)
        return f"Deposit Processed. New Balance: {backend.check_balance(acc_no):.2f}"

    make_page("Deposit", "Add money to an account.",
              [("Account Number", ""), ("Deposit Amount", "")], "Submit Deposit", deposit)


def show_withdrawal():
    def withdraw(acc_no, amt):
        acc_no, amt = int(acc_no), float(amt)
        backend.process_withdrawal(acc_no, amt)
        return f"Withdrawal Processed. New Balance: {backend.check_balance(acc_no):.2f}"

    make_page("Withdrawal", "Take money out of an account.",
              [("Account Number", ""), ("Withdrawal Amount", "")], "Submit Withdrawal", withdraw)


def show_balance():
    def fetch(acc_no):
        return f"Current Balance: {backend.check_balance(int(acc_no)):.2f}"

    make_page("Check Balance", "Look up an account balance.",
              [("Account Number", "")], "Check Balance", fetch)


def show_help():
    clear_content()
    Label(content, text="Help", bg=bg, fg=text, font=(font, 20, "bold")).pack(anchor="w")
    Label(content, bg=card, fg=text, font=(font, 11), justify="left", anchor="w",
          padx=28, pady=24, highlightthickness=1, highlightbackground=border,
          text="1. Register as a new user on the Home page.\n\n"
               "2. Click 'Login here' if you already have an account.\n\n"
               "3. Use the menu on the left to create accounts or make transactions."
          ).pack(fill="x", pady=(18, 0))


# ---------- Window ----------
root = Tk()
root.title("Online Banking Management System")
root.geometry("820x640")
root.minsize(760, 600)
root.configure(bg=bg)

sidebar = Frame(root, bg=navy, width=220)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)
Label(sidebar, text="Online Banking", bg=navy, fg="white",
      font=(font, 16, "bold")).pack(anchor="w", padx=20, pady=(26, 0))
Label(sidebar, text="Management System", bg=navy, fg="#94A3B8",
      font=(font, 10)).pack(anchor="w", padx=20, pady=(0, 24))

content = Frame(root, bg=bg, padx=36, pady=30)
content.pack(side="left", fill="both", expand=True)

nav_buttons = []


def open_page(button, page):
    for other in nav_buttons:
        other.config(bg=navy)
    button.config(bg=accent)
    page()


for name, page in [("Home", show_register), ("Savings Account", show_savings),
                   ("Current Account", show_current), ("Deposit", show_deposit),
                   ("Withdrawal", show_withdrawal), ("Check Balance", show_balance),
                   ("Help", show_help)]:
    btn = Button(sidebar, text=name, anchor="w", bg=navy, fg="white",
                 activebackground=navy_hover, activeforeground="white", relief="flat",
                 bd=0, cursor="hand2", font=(font, 11), padx=20, pady=9)
    btn.config(command=lambda b=btn, p=page: open_page(b, p))
    btn.pack(fill="x")
    nav_buttons.append(btn)

open_page(nav_buttons[0], show_register)
root.mainloop()