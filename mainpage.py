from tkinter import *
from tkinter import messagebox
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

def open_gov_guidelines(event):
    webbrowser.open("https://www.rbi.org.in/")
def open_login_page(event):
    login_win=Toplevel()
    login_win.title("User Login")
    login_win.geometry("300x250")
    Label(login_win,text="Email/User ID:").pack(pady=(10,0))
    login_email_entry=Entry(login_win,width=25)
    login_email_entry.pack(pady=5)
    Label(login_win,text="Password;").pack(pady=(5,0))
    login_pass_entry=Entry(login_win,width=25,show="*")
    login_pass_entry.pack(pady=5)
    def attempt_login():
        email=login_email_entry.get()
        password=login_pass_entry.get()
        if email  != "" and password !="":
            messagebox.showinfo("Success","login Successful!",parent=login_win)
            login_win.destroy()
        else:
            messagebox.showerror("Error","Please fill all details correctly!",parent=login_win)
    Button(login_win,text="Login",command=attempt_login).pack(pady=15)
        
def register_user():
    name=e1.get()
    email=e2.get()
    password=e3.get()
    if name != "" and email != "" and password != "":
        l4.config(text="Registration Successful!",fg="green")
    else:
        l4.config(text="Invalid Entry!",fg="red")
def call_create_savings():
    sav_win = Toplevel(root)
    sav_win.title("Create Savings Account")
    sav_win.geometry("320x250")
    Label(sav_win,text="Account Holder Name:").pack(pady=(10,0))
    name_entry=Entry(sav_win,width=25)
    name_entry.pack(pady=5)
    
    Label(sav_win,text="Assign Account Number:").pack(pady=(5,0))
    acc_entry=Entry(sav_win,width=25)
    acc_entry.pack(pady=5)
    Label(sav_win,text="Initial Deposit Amount:").pack(pady=(5,0))
    amt_entry=Entry(sav_win,width=25)
    amt_entry.pack(pady=5)
    def submit_savings():
        try:
            name = name_entry.get().encode('utf-8')
            acc_no = int(acc_entry.get())
            amt = float(amt_entry.get())
            backend.create_savings_acc(name,acc_no,amt,500.0)
            messagebox.showinfo("Success",f"Savings Account {acc_no} Created Successfully",parent=sav_win)
            sav_win.destroy()
        except ValueError:
            messagebox.showerror("Error","Account Number and Amount must be numeric.",parent=sav_win)
    Button(sav_win,text="Create Account",command=submit_savings).pack(pady=15)



def call_create_current():
    curr_win = Toplevel(root)
    curr_win.title("Create Current Account")
    curr_win.geometry("320x250")
    Label(curr_win,text="Account Holder Name:").pack(pady=(10,0))
    name_entry=Entry(curr_win,width=25)
    name_entry.pack(pady=5)
    Label(curr_win,text="Assign Account Number:").pack(pady=(5,0))
    acc_entry=Entry(curr_win,width=25)
    acc_entry.pack(pady=5)
    Label(curr_win,text="Initial Deposit Amount:").pack(pady=(5,0))
    amt_entry=Entry(curr_win,width=25)
    amt_entry.pack(pady=5)
    def submit_current():
        try:
            name = name_entry.get().encode('utf-8')
            acc_no = int(acc_entry.get())
            amt = float(amt_entry.get())
            backend.create_current_acc(name,acc_no,amt,10000.0)
            messagebox.showinfo("Success",f"Currrent Account {acc_no} Created Successfully",parent=curr_win)
            curr_win.destroy()
        except ValueError:
            messagebox.showerror("Error","Please enter valid numeric values.",parent=curr_win)
    Button(curr_win,text="Create Account",command=submit_current).pack(pady=15)
    


    
def call_withdrawal():
    with_win = Toplevel(root)
    with_win.title("Withdrawal")
    with_win.geometry("320x250")
    Label(with_win,text="Account Number:").pack(pady=(10,0))
    acc_entry=Entry(with_win,width=25)
    acc_entry.pack(pady=5)
    Label(with_win,text="Withdrawal Amount:").pack(pady=(5,0))
    amt_entry=Entry(with_win,width=25)
    amt_entry.pack(pady=5)
    
    def submit_withdrawal():
            try:
                
                acc_no = int(acc_entry.get())
                amt = float(amt_entry.get())
                backend.process_withdrawal(acc_no, amt)

                new_balance=backend.check_balance(acc_no)
                messagebox.showinfo("Success",f"Withdrawal Processed.\nNew Balance:{new_balance:.2f}",parent=with_win)
                with_win.destroy()
            except ValueError:
                messagebox.showerror("Error","Please enter valid numeric values.",parent=with_win)
    Button(with_win,text="Submit Withdrawal",command=submit_withdrawal).pack(pady=15)
    
def call_deposit():
    dep_win = Toplevel(root)
    dep_win.title("Deposit")
    dep_win.geometry("320x250")
    Label(dep_win,text="Account Number:").pack(pady=(10,0))
    acc_entry=Entry(dep_win,width=25)
    acc_entry.pack(pady=5)
    Label(dep_win,text="Deposit Amount:").pack(pady=(5,0))
    amt_entry=Entry(dep_win,width=25)
    amt_entry.pack(pady=5)
        
    def submit_deposit():
        try:
                    
            acc_no = int(acc_entry.get())
            amt = float(amt_entry.get())
            backend.process_deposit(acc_no, amt)
            new_balance=backend.check_balance(acc_no)
            messagebox.showinfo("Success",f"Withdrawal Processed.\nNew Balance:{new_balance:.2f}",parent=dep_win)
            dep_win.destroy()
        except ValueError:
            messagebox.showerror("Error","Please enter valid numeric values.",parent=dep_win)
    Button(dep_win,text="Submit Deposit",command=submit_deposit).pack(pady=15)
        
    
def call_get_balance():
    bal_win=Toplevel(root)
    bal_win.title("Check Balance")
    bal_win.geometry("300x150")
    Label(bal_win,text="Account Number:").pack(pady=(10,0))
    acc_entry=Entry(bal_win,width=25)
    acc_entry.pack(pady=5)
    def fetch_balance():
        try:
            acc_no=int(acc_entry.get())
            current_balance=backend.check_balance(acc_no)
            messagebox.showinfo("Balance",f"Current Balance: {current_balance:.2f}",parent=bal_win)
        except ValueError:
            messagebox.showerror("Error","Please enter a valid numeric value.",parent=bal_win)
    Button(bal_win,text="Check Balance",command=fetch_balance).pack(pady=15)


def show_help():
    help_text=(
        "Banking System Help\n\n"
        "1.Register as a new user on the main screen.\n"
        "2.Click 'Login Here' if you already have an account.\n"
        "3.Use the Services menuto create accounts or perform transactions.\n"
        
    )
    messagebox.showinfo("Help/Instructions",help_text)

root=Tk()
root.title("Online Banking Management System")
root.geometry("500x650")
root.configure(padx=20,pady=20)

Label(root,text='Online Banking Management System',font=('Arial',16,"bold")).pack(pady=(0,10))
Label(root,text="Welcome to Online Banking Management System!",font=('Arial',12)).pack(anchor="w",pady=(0,10))
guideline_frame=Frame(root)
guideline_frame.pack(anchor="w",pady=(0,20))
Label(guideline_frame,text="Before you start your journey, get to know about Banking Rules and Guidelines at ").pack(side='left')
gov_link = Label(guideline_frame, text="official gov guidelines",fg="blue",font=("Arial",10,"underline"))
gov_link.pack(side="left")
gov_link.bind("<Button-1>",open_gov_guidelines)

reg_frame=Frame(root)
reg_frame.pack(anchor="w",fill="x",pady=(0,20))
Label(reg_frame,text="Register here as a new user:",font=('Arial',11,"bold")).grid(row=0,column=0,columnspan=2,pady=(0,10),sticky="w")
Label(reg_frame,text="Name:").grid(row=1,column=0,sticky="w",pady=2)
Label(reg_frame,text="E-mail ID:").grid(row=2,column=0,sticky="w",pady=2)
Label(reg_frame,text="Password:").grid(row=3,column=0,sticky="w",pady=2)
e1=Entry(reg_frame,width=30)
e2=Entry(reg_frame,width=30)
e3=Entry(reg_frame,width=30,show="*")
e1.grid(row=1,column=1,sticky="w",padx=10,pady=2)
e2.grid(row=2,column=1,sticky="w",padx=10,pady=2)
e3.grid(row=3,column=1,sticky="w",padx=10,pady=2)
Button(reg_frame,text="Register",command=register_user,width=10).grid(row=4,column=1,sticky="w",padx=10,pady=10)
l4=Label(reg_frame,text="")
l4.grid(row=5,column=0,columnspan=2,sticky="w")

login_frame=Frame(reg_frame)
login_frame.grid(row=6,column=0,columnspan=2,sticky="w",pady=(5,0))
Label(login_frame,text="Already a user? ").pack(side="left")
login_link=Label(login_frame,text="<login here>",fg="blue",font=("Arial",10,'underline'))
login_link.pack(side="left")
login_link.bind("<Button-1>",open_login_page)
services_frame = Frame(root)
services_frame.pack(anchor="w",fill="x",pady=10)
Label(services_frame, text="Services:",font=('Arial',12,"bold")).pack(anchor="w",pady=(0,10))
Button(services_frame,text="Create Savings Account",width=25,anchor="w",command=call_create_savings).pack(anchor="w",pady=3)
Button(services_frame,text="Create Current Account",width=25,anchor="w",command=call_create_current).pack(anchor="w",pady=3)
Button(services_frame,text="Withdrawal",width=25,anchor="w",command=call_withdrawal).pack(anchor="w",pady=3)
Button(services_frame,text="Deposit",width=25,anchor="w",command=call_deposit).pack(anchor="w",pady=3)
Button(services_frame,text="Get Balance",width=25,anchor="w",command=call_get_balance).pack(anchor="w",pady=3)
Button(services_frame, text="Help",width=25,anchor="w",command=show_help).pack(anchor="w",pady=2)

root.mainloop()







