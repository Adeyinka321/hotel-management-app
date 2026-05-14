import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk

from db import validate_user, get_user_role
from signup import open_signup_dialog


def open_login_dialog(parent, on_success=None, on_cancel=None):
    parent.withdraw()
    login_win = tk.Toplevel(parent)
    login_win.geometry('400x300')
    login_win.title('Login')

    bg_image = Image.open('hotel.jpg')
    bg_image = bg_image.resize((400, 300), Image.Resampling.LANCZOS)
    bg_photo = ImageTk.PhotoImage(bg_image)

    background_label = tk.Label(login_win, image=bg_photo)
    background_label.image = bg_photo
    background_label.place(x=0, y=0, relwidth=1, relheight=1)

    content_frame = tk.Frame(login_win, bg='#ffffff', bd=0, highlightthickness=0)
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    tk.Label(content_frame, text='Username', font=('Verdana', 10, 'bold'), bg='#ffffff').grid(row=0, column=0, pady=8, sticky='w')
    entry_user = tk.Entry(content_frame)
    entry_user.grid(row=1, column=0, padx=10, pady=4)

    tk.Label(content_frame, text='Password', font=('Verdana', 10, 'bold'), bg='#ffffff').grid(row=2, column=0, pady=8, sticky='w')
    entry_pass = tk.Entry(content_frame, show='*')
    entry_pass.grid(row=3, column=0, padx=10, pady=4)

    def login():
        username = entry_user.get().strip()
        password = entry_pass.get().strip()

        if validate_user(username, password):
            role = get_user_role(username)
            messagebox.showinfo('Success', f'Login successful as {role}')
            login_win.destroy()
            if on_success:
                on_success(username, role)
        else:
            messagebox.showerror('Error', 'Invalid login details')

    def close_login():
        login_win.destroy()
        if on_cancel:
            on_cancel()

    login_win.protocol('WM_DELETE_WINDOW', close_login)

    tk.Button(content_frame, text='Login', command=login).grid(row=4, column=0, pady=16)
    tk.Button(content_frame, text='Sign Up', command=lambda: open_signup_dialog(login_win), bg='#1b224c', fg='white', bd=0, activebackground='#2f3b77').grid(row=5, column=0, pady=6)
