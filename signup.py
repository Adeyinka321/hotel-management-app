import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk

from db import create_user, init_db


def open_signup_dialog(parent):
    parent.withdraw()
    init_db()

    signup_win = tk.Toplevel(parent)
    signup_win.geometry('420x360')
    signup_win.title('Sign Up')

    bg_image = Image.open('hotel.jpg')
    bg_image = bg_image.resize((420, 360), Image.Resampling.LANCZOS)
    bg_photo = ImageTk.PhotoImage(bg_image)

    background_label = tk.Label(signup_win, image=bg_photo)
    background_label.image = bg_photo
    background_label.place(x=0, y=0, relwidth=1, relheight=1)

    content_frame = tk.Frame(signup_win, bg='#ffffff', bd=0, highlightthickness=0)
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    tk.Label(content_frame, text='Create a new account', font=('Verdana', 12, 'bold'), bg='#ffffff').grid(row=0, column=0, pady=(0, 12), sticky='w')
    tk.Label(content_frame, text='Username', font=('Verdana', 10, 'bold'), bg='#ffffff').grid(row=1, column=0, pady=6, sticky='w')
    entry_user = tk.Entry(content_frame)
    entry_user.grid(row=2, column=0, padx=10, pady=4)

    tk.Label(content_frame, text='Password', font=('Verdana', 10, 'bold'), bg='#ffffff').grid(row=3, column=0, pady=6, sticky='w')
    entry_pass = tk.Entry(content_frame, show='*')
    entry_pass.grid(row=4, column=0, padx=10, pady=4)

    tk.Label(content_frame, text='Confirm Password', font=('Verdana', 10, 'bold'), bg='#ffffff').grid(row=5, column=0, pady=6, sticky='w')
    entry_confirm = tk.Entry(content_frame, show='*')
    entry_confirm.grid(row=6, column=0, padx=10, pady=4)

    tk.Label(content_frame, text='Role', font=('Verdana', 10, 'bold'), bg='#ffffff').grid(row=7, column=0, pady=6, sticky='w')
    role_var = tk.StringVar(value='customer')
    tk.Radiobutton(content_frame, text='Customer', variable=role_var, value='customer', bg='#ffffff').grid(row=8, column=0, sticky='w')
    tk.Radiobutton(content_frame, text='Staff', variable=role_var, value='staff', bg='#ffffff').grid(row=9, column=0, sticky='w')

    def signup():
        username = entry_user.get().strip()
        password = entry_pass.get().strip()
        confirm_password = entry_confirm.get().strip()
        role = role_var.get()

        if not username or not password:
            messagebox.showwarning('Validation', 'Please enter a username and password.')
            return

        if password != confirm_password:
            messagebox.showerror('Validation', 'Passwords do not match.')
            return

        if create_user(username, password, role):
            messagebox.showinfo('Success', 'Account created successfully. You can now log in.')
            signup_win.destroy()
            parent.deiconify()
        else:
            messagebox.showerror('Error', 'Username already exists. Please choose a different one.')

    def close_signup():
        signup_win.destroy()
        parent.deiconify()

    signup_win.protocol('WM_DELETE_WINDOW', close_signup)

    tk.Button(content_frame, text='Sign Up', command=signup, bg='#ff8c42', fg='white', bd=0, width=18, activebackground='#ffa35a').grid(row=10, column=0, pady=16)
