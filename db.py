import sqlite3
from pathlib import Path
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

DB_PATH = Path(__file__).with_name('hotel.db')

ROOM_CAPACITY = {
    'Deluxe Room': 5,
    'Suite': 3,
    'Executive Suite': 2,
    'Family Room': 4,
    'Presidential Suite': 1
}


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            '''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'customer'
            )
            '''
        )
        cursor.execute(
            '''
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                room_type TEXT NOT NULL,
                checkin_date TEXT NOT NULL,
                nights INTEGER NOT NULL,
                guests INTEGER NOT NULL,
                special_requests TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            '''
        )

        # Ensure old databases without the `role` column are migrated.
        cursor.execute("PRAGMA table_info(users)")
        columns = [row[1] for row in cursor.fetchall()]
        if 'role' not in columns:
            cursor.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'customer'")

        conn.commit()

        cursor.execute('SELECT COUNT(*) FROM users')
        total_users = cursor.fetchone()[0]
        if total_users == 0:
            cursor.execute(
                'INSERT INTO users (username, password, role) VALUES (?, ?, ?)',
                ('admin', '1234', 'staff')
            )
            conn.commit()


def validate_user(username, password):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT 1 FROM users WHERE username = ? AND password = ?',
            (username, password)
        )
        return cursor.fetchone() is not None


def get_bookings_count(room_type, checkin_date):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT COUNT(*) FROM bookings WHERE room_type = ? AND checkin_date = ?',
            (room_type, checkin_date)
        )
        return cursor.fetchone()[0]


def is_room_available(room_type, checkin_date):
    booked = get_bookings_count(room_type, checkin_date)
    capacity = ROOM_CAPACITY.get(room_type, 0)
    return booked < capacity


def create_user(username, password, role='customer'):
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO users (username, password, role) VALUES (?, ?, ?)',
                (username, password, role)
            )
            conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def get_user_role(username):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT role FROM users WHERE username = ?', (username,))
        result = cursor.fetchone()
        return result[0] if result else None


def create_booking(username, room_type, checkin_date, nights, guests, special_requests=''):
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO bookings (username, room_type, checkin_date, nights, guests, special_requests) VALUES (?, ?, ?, ?, ?, ?)',
                (username, room_type, checkin_date, nights, guests, special_requests)
            )
            conn.commit()
        return True
    except sqlite3.Error:
        return False


def get_bookings_by_username(username):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT id, username, room_type, checkin_date, nights, guests, special_requests, created_at FROM bookings WHERE username = ? ORDER BY created_at DESC',
            (username,)
        )
        return cursor.fetchall()


def show_database_status():
    init_db()

    root = tk.Tk()
    root.title('Hotel Database Status')
    root.geometry('800x600')
    root.resizable(False, False)

    bg_image = Image.open('hotel.jpg')
    bg_image = bg_image.resize((800, 600), Image.Resampling.LANCZOS)
    bg_photo = ImageTk.PhotoImage(bg_image)

    background_label = tk.Label(root, image=bg_photo)
    background_label.image = bg_photo
    background_label.place(x=0, y=0, relwidth=1, relheight=1)

    content_frame = tk.Frame(root, bg='#ffffff', bd=0, highlightthickness=0)
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    tk.Label(content_frame, text='Hotel Database Status', font=('Helvetica', 18, 'bold'), bg='#ffffff').pack(pady=10)

    info_frame = tk.Frame(content_frame, bg='#ffffff')
    info_frame.pack(pady=10)

    tk.Label(info_frame, text=f'Database Path: {DB_PATH}', font=('Helvetica', 10), bg='#ffffff').grid(row=0, column=0, sticky='w', padx=10)
    tk.Label(info_frame, text=f'File Exists: {DB_PATH.exists()}', font=('Helvetica', 10), bg='#ffffff').grid(row=1, column=0, sticky='w', padx=10)

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM users')
        user_count = cursor.fetchone()[0]
        tk.Label(info_frame, text=f'Total Users: {user_count}', font=('Helvetica', 10), bg='#ffffff').grid(row=2, column=0, sticky='w', padx=10)

        cursor.execute('SELECT COUNT(*) FROM bookings')
        booking_count = cursor.fetchone()[0]
        tk.Label(info_frame, text=f'Total Bookings: {booking_count}', font=('Helvetica', 10), bg='#ffffff').grid(row=3, column=0, sticky='w', padx=10)

    notebook = ttk.Notebook(content_frame)
    notebook.pack(fill='both', expand=True, padx=10, pady=10)

    users_frame = tk.Frame(notebook, bg='#ffffff')
    notebook.add(users_frame, text='Users')

    users_tree = ttk.Treeview(users_frame, columns=('ID', 'Username'), show='headings', height=12)
    users_tree.heading('ID', text='ID')
    users_tree.heading('Username', text='Username')
    users_tree.column('ID', width=80)
    users_tree.column('Username', width=300)

    users_scrollbar = ttk.Scrollbar(users_frame, orient='vertical', command=users_tree.yview)
    users_tree.configure(yscrollcommand=users_scrollbar.set)

    users_tree.pack(side='left', fill='both', expand=True)
    users_scrollbar.pack(side='right', fill='y')

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id, username FROM users ORDER BY id')
        for row in cursor.fetchall():
            users_tree.insert('', 'end', values=row)

    bookings_frame = tk.Frame(notebook, bg='#ffffff')
    notebook.add(bookings_frame, text='Bookings')

    bookings_tree = ttk.Treeview(bookings_frame, columns=('ID', 'Username', 'Room Type', 'Check-in', 'Nights', 'Guests'), show='headings', height=12)
    bookings_tree.heading('ID', text='ID')
    bookings_tree.heading('Username', text='Username')
    bookings_tree.heading('Room Type', text='Room Type')
    bookings_tree.heading('Check-in', text='Check-in')
    bookings_tree.heading('Nights', text='Nights')
    bookings_tree.heading('Guests', text='Guests')

    bookings_tree.column('ID', width=60)
    bookings_tree.column('Username', width=120)
    bookings_tree.column('Room Type', width=120)
    bookings_tree.column('Check-in', width=100)
    bookings_tree.column('Nights', width=60)
    bookings_tree.column('Guests', width=60)

    bookings_scrollbar = ttk.Scrollbar(bookings_frame, orient='vertical', command=bookings_tree.yview)
    bookings_tree.configure(yscrollcommand=bookings_scrollbar.set)

    bookings_tree.pack(side='left', fill='both', expand=True)
    bookings_scrollbar.pack(side='right', fill='y')

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, room_type, checkin_date, nights, guests FROM bookings ORDER BY id')
        for row in cursor.fetchall():
            bookings_tree.insert('', 'end', values=row)

    tk.Button(content_frame, text='Close', command=root.destroy, bg='#ff8c42', fg='white', bd=0, activebackground='#ffa35a').pack(pady=10)

    root.mainloop()


if __name__ == '__main__':
    show_database_status()
