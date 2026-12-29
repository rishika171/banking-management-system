from tkinter import *
from tkinter import messagebox, ttk
import webbrowser

from bank_api import Bank, BankError, rupees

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
        except ValueError as error:      # BankError is a ValueError
            set_status(status, str(error), ok=False)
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
        bank.register(name, email, password)
        return "Registration successful! You can now log in."

    box = make_page("Welcome", "Register here as a new user.",
                    [("Name", ""), ("E-mail ID", ""), ("Password (at least 8 characters)", "*")],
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
        bank.login(email, password)
        return "Login successful!"

    make_page("Login", "Sign in to your account.",
              [("Registered E-mail", ""), ("Password", "*")], "Login", login)


def logout():
    bank.logout()
    show_login()


ACCOUNT_FIELDS = [("Assign Account Number", ""), ("Initial Deposit Amount", "")]


def show_new_account(acc_type, title, subtitle):
    def create(acc_no, amount):
        number = bank.open_account(acc_type, acc_no, amount)
        return f"{title} {number} created successfully."

    # The holder is the logged-in user, so no name field is needed.
    make_page(title, subtitle, ACCOUNT_FIELDS, "Create Account", create)


def show_savings():
    show_new_account("SAVINGS", "Savings Account", "Minimum balance: Rs 500.")


def show_current():
    show_new_account("CURRENT", "Current Account", "Overdraft limit: Rs 10,000.")


def show_deposit():
    def deposit(acc_no, amount):
        return f"Deposit successful. New balance: {rupees(bank.deposit(acc_no, amount))}"

    make_page("Deposit", "Add money to an account.",
              [("Account Number", ""), ("Deposit Amount", "")], "Submit Deposit", deposit)


def show_withdrawal():
    def withdraw(acc_no, amount):
        return f"Withdrawal successful. New balance: {rupees(bank.withdraw(acc_no, amount))}"

    make_page("Withdrawal", "Take money out of an account.",
              [("Account Number", ""), ("Withdrawal Amount", "")], "Submit Withdrawal", withdraw)


def show_balance():
    def fetch(acc_no):
        return f"Current balance: {rupees(bank.balance(acc_no))}"

    make_page("Check Balance", "Look up an account balance.",
              [("Account Number", "")], "Check Balance", fetch)


def show_history():
    def fetch(acc_no):
        rows = bank.history(acc_no)
        table.delete(*table.get_children())
        for row in rows:
            table.insert("", END, values=row)
        return f"Showing {len(rows)} most recent transaction(s)."

    make_page("History", "Recent transactions of an account.",
              [("Account Number", "")], "Show History", fetch)
    columns = ("Date", "Type", "Amount", "Balance")
    table = ttk.Treeview(content, columns=columns, show="headings", height=8)
    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=120, anchor="w")
    table.pack(fill="both", expand=True, pady=(14, 0))


def show_help():
    clear_content()
    Label(content, text="Help", bg=bg, fg=text, font=(font, 20, "bold")).pack(anchor="w")
    Label(content, bg=card, fg=text, font=(font, 11), justify="left", anchor="w",
          padx=28, pady=24, highlightthickness=1, highlightbackground=border,
          text="1. Register as a new user on the Home page.\n\n"
               "2. Click 'Login here' if you already have an account.\n\n"
               "3. Use the menu on the left to create accounts or make transactions.\n\n"
               "4. You can only view and use accounts opened under your own login."
          ).pack(fill="x", pady=(18, 0))


# ---------- Window ----------
root = Tk()
try:
    bank = Bank()
    bank.connect()
except (OSError, BankError) as error:
    root.withdraw()
    messagebox.showerror("Cannot start", str(error))
    raise SystemExit(1)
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


PROTECTED = {show_savings, show_current, show_deposit, show_withdrawal,
             show_balance, show_history}


def open_page(button, page):
    if page in PROTECTED and bank.user_id is None:
        button, page = nav_buttons[1], show_login
    for other in nav_buttons:
        other.config(bg=navy)
    button.config(bg=accent)
    page()


for name, page in [("Home", show_register), ("Login", show_login),
                   ("Savings Account", show_savings),
                   ("Current Account", show_current), ("Deposit", show_deposit),
                   ("Withdrawal", show_withdrawal), ("Check Balance", show_balance),
                   ("History", show_history), ("Help", show_help),
                   ("Logout", logout)]:
    btn = Button(sidebar, text=name, anchor="w", bg=navy, fg="white",
                 activebackground=navy_hover, activeforeground="white", relief="flat",
                 bd=0, cursor="hand2", font=(font, 11), padx=20, pady=9)
    btn.config(command=lambda b=btn, p=page: open_page(b, p))
    btn.pack(fill="x")
    nav_buttons.append(btn)

open_page(nav_buttons[0], show_register)
try:
    root.mainloop()
finally:
    bank.close()        # release the database connection
