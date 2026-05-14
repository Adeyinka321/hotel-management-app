import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk

from db import init_db, show_database_status
from login import open_login_dialog
from signup import open_signup_dialog
from booking import open_booking_dialog


def open_info_dialog(parent, title, heading, content):
    parent.withdraw()
    info_win = tk.Toplevel(parent)
    info_win.geometry('460x320')
    info_win.title(title)
    info_win.resizable(False, False)

    bg_image = Image.open('hotel.jpg')
    bg_image = bg_image.resize((460, 320), Image.Resampling.LANCZOS)
    bg_photo = ImageTk.PhotoImage(bg_image)

    background_label = tk.Label(info_win, image=bg_photo)
    background_label.image = bg_photo
    background_label.place(x=0, y=0, relwidth=1, relheight=1)

    content_frame = tk.Frame(info_win, bg='#ffffff', bd=0, highlightthickness=0)
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    tk.Label(content_frame, text=heading, font=('Verdana', 14, 'bold'), bg='#ffffff').pack(pady=(0, 10), padx=10, anchor='w')
    tk.Label(content_frame, text=content, font=('Verdana', 10), bg='#ffffff', wraplength=420, justify='left').pack(padx=10)

    def close_info():
        info_win.destroy()
        parent.deiconify()

    tk.Button(content_frame, text='Close', command=close_info, bg='#ff8c42', fg='white', bd=0, width=12, activebackground='#ffa35a').pack(pady=16)
    info_win.protocol('WM_DELETE_WINDOW', close_info)


def show_about_us(root):
    open_info_dialog(
        root,
        'About Us',
        'About GRAND HOTEL',
        'Grand Hotel offers luxury rooms, premium dining, and an unforgettable stay. Experience personalized service in a calm, elegant atmosphere.'
    )


def show_contact(root):
    open_info_dialog(
        root,
        'Contact',
        'Contact Us',
        'Phone: 08127448855\nEmail: Balogunagbajegafar@gmail.com\n\nOur team is ready to help you book your ideal stay.'
    )


def show_booking(user_state, root):
    if user_state['username']:
        open_booking_dialog(root, user_state['username'])
    else:
        root.withdraw()
        messagebox.showwarning('Login Required', 'Please login before booking.')
        root.deiconify()


def show_staff_panel(root):
    show_database_status(root)


def create_main_window():
    init_db()

    root = tk.Tk()
    root.geometry('1000x800+300+0')
    root.title('GRAND HOTEL')
    root.configure(bg='#111026')
    root.resizable(False, False)

    bg_image = Image.open('hotel.jpg')
    bg_image = bg_image.resize((1000, 800), Image.Resampling.LANCZOS)
    bg_photo = ImageTk.PhotoImage(bg_image)

    bg_label = tk.Label(root, image=bg_photo)
    bg_label.place(relx=0, rely=0, relwidth=1, relheight=1)
    bg_label.image = bg_photo

    header = tk.Frame(root, bg='#0a0e2b', height=70)
    header.place(relwidth=1, y=0)

    logo_frame = tk.Frame(header, bg='#0a0e2b')
    logo_frame.pack(side=tk.LEFT, padx=20)

    logo_canvas = tk.Canvas(logo_frame, width=48, height=48, bg='#0a0e2b', highlightthickness=0)
    logo_canvas.pack(side=tk.LEFT, padx=(0, 14))
    logo_canvas.create_oval(4, 4, 44, 44, fill='#ff8c42', outline='')
    logo_canvas.create_text(24, 26, text='G', fill='white', font=('Helvetica', 20, 'bold'))

    logo_text = tk.Frame(logo_frame, bg='#0a0e2b')
    logo_text.pack(side=tk.LEFT)
    tk.Label(logo_text, text='GRAND', fg='#ff8c42', bg='#0a0e2b', font=('Helvetica', 9, 'bold')).pack(anchor='w')
    tk.Label(logo_text, text='HOTEL', fg='white', bg='#0a0e2b', font=('Helvetica', 18, 'bold')).pack(anchor='w')

    title = tk.Label(header, text='GRAND HOTEL', fg='white', bg='#0a0e2b', font=('Helvetica', 24, 'bold'))
    title.pack(side=tk.LEFT, padx=12)

    user_state = {'username': None, 'role': None}

    def handle_logout():
        user_state['username'] = None
        user_state['role'] = None
        status_label.config(text='Not signed in')
        btn_staff.pack_forget()
        btn_logout.pack_forget()

    def handle_login_success(username, role):
        user_state['username'] = username
        user_state['role'] = role
        status_label.config(text=f'Signed in as {username} ({role})')
        messagebox.showinfo('Welcome', f'Welcome, {username}! You are logged in as {role}.')
        if role == 'staff':
            btn_staff.pack(side=tk.RIGHT, padx=10, pady=16)
        btn_logout.pack(side=tk.RIGHT, padx=10, pady=16)
        root.deiconify()

    def handle_login_cancel():
        root.deiconify()

    btn_about = tk.Button(header, text='About Us', command=lambda: show_about_us(root), width=12, bg='#1b224c', fg='white', bd=0, activebackground='#2f3b77')
    btn_about.pack(side=tk.RIGHT, padx=10, pady=16)

    btn_contact = tk.Button(header, text='Contact', command=lambda: show_contact(root), width=12, bg='#1b224c', fg='white', bd=0, activebackground='#2f3b77')
    btn_contact.pack(side=tk.RIGHT, padx=10, pady=16)

    btn_booking = tk.Button(header, text='Booking', command=lambda: show_booking(user_state, root), width=12, bg='#1b224c', fg='white', bd=0, activebackground='#2f3b77')
    btn_booking.pack(side=tk.RIGHT, padx=10, pady=16)

    btn_signup = tk.Button(header, text='Sign Up', command=lambda: open_signup_dialog(root), width=12, bg='#2f3b77', fg='white', bd=0, activebackground='#3f4f8c')
    btn_signup.pack(side=tk.RIGHT, padx=10, pady=16)

    btn_login = tk.Button(header, text='Login', command=lambda: open_login_dialog(root, handle_login_success, handle_login_cancel), width=12, bg='#ff8c42', fg='white', bd=0, activebackground='#ffa35a')
    btn_login.pack(side=tk.RIGHT, padx=10, pady=16)

    btn_staff = tk.Button(header, text='Staff Panel', command=lambda: show_staff_panel(root), width=12, bg='#ff0000', fg='white', bd=0, activebackground='#ff4444')

    btn_logout = tk.Button(header, text='Logout', command=lambda: handle_logout(), width=12, bg='#666666', fg='white', bd=0, activebackground='#888888')

    hero_frame = tk.Frame(root, bg='#111026', bd=0)
    hero_frame.place(relx=0.05, rely=0.13, relwidth=0.9, relheight=0.35)

    hero_title = tk.Label(hero_frame, text='Experience Luxury Living', fg='white', bg='#111026', font=('Helvetica', 36, 'bold'))
    hero_title.pack(anchor='w', pady=(20, 8), padx=20)

    hero_text = tk.Label(hero_frame, text='Discover premium rooms, gourmet dining, and personalized service designed for your comfort.', fg='#dcdce3', bg='#111026', font=('Helvetica', 14), wraplength=560, justify='left')
    hero_text.pack(anchor='w', padx=20)

    cta_frame = tk.Frame(hero_frame, bg='#111026')
    cta_frame.pack(anchor='w', padx=20, pady=18)

    btn_cta = tk.Button(cta_frame, text='Book a Room', command=lambda: show_booking(user_state, root), fg='white', bg='#ff8c42', bd=0, width=14, height=2, activebackground='#ffa35a')
    btn_cta.pack(side=tk.LEFT)

    btn_tour = tk.Button(cta_frame, text='View Amenities', command=lambda: show_about_us(root), fg='white', bg='#1b224c', bd=0, width=14, height=2, activebackground='#2f3b77')
    btn_tour.pack(side=tk.LEFT, padx=12)

    status_label = tk.Label(root, text='Not signed in', font=('Helvetica', 12), fg='white', bg='#111026')
    status_label.place(relx=0.05, rely=0.5)

    offerings_frame = tk.Frame(root, bg='#0f1430')
    offerings_frame.place(relx=0.05, rely=0.55, relwidth=0.9, relheight=0.35)

    section_title = tk.Label(offerings_frame, text='Featured Services', fg='white', bg='#0f1430', font=('Helvetica', 20, 'bold'))
    section_title.pack(anchor='w', padx=20, pady=(18, 8))

    cards_frame = tk.Frame(offerings_frame, bg='#0f1430')
    cards_frame.pack(fill='both', expand=True, padx=20, pady=10)

    def create_card(parent, title_text, detail_text):
        card = tk.Frame(parent, bg='#161b48', bd=0, relief='flat')
        card.pack(side='left', expand=True, fill='both', padx=10)
        tk.Label(card, text=title_text, fg='white', bg='#161b48', font=('Helvetica', 16, 'bold')).pack(anchor='nw', pady=(16, 6), padx=16)
        tk.Label(card, text=detail_text, fg='#c2c7e8', bg='#161b48', font=('Helvetica', 11), wraplength=240, justify='left').pack(anchor='nw', pady=(0, 16), padx=16)
        tk.Button(card, text='Learn More', bg='#ff8c42', fg='white', bd=0, activebackground='#ffa35a').pack(anchor='sw', pady=12, padx=16)
        return card

    create_card(cards_frame, 'Deluxe Rooms', 'Spacious suites with panoramic views, plush bedding, and smart room controls.')
    create_card(cards_frame, 'Wellness & Spa', 'Relax with premium spa treatments, sauna access, and a tranquil lounge.')
    create_card(cards_frame, 'Gourmet Dining', 'Enjoy signature cuisine, curated wine lists, and private dining experiences.')

    footer = tk.Frame(root, bg='#0a0e2b', height=60)
    footer.place(relwidth=1, rely=0.92)

    tk.Label(footer, text='© 2026 Grand Hotel | Designed for comfort and elegance', fg='#7d7fc7', bg='#0a0e2b', font=('Helvetica', 10)).pack(pady=16)

    root.mainloop()


if __name__ == '__main__':
    create_main_window()
