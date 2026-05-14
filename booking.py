import datetime
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk

from db import create_booking, get_bookings_by_username, is_room_available

ROOM_TYPES = [
    'Deluxe Room',
    'Suite',
    'Executive Suite',
    'Family Room',
    'Presidential Suite'
]


def open_booking_dialog(parent, username):
    parent.withdraw()
    booking_win = tk.Toplevel(parent)
    booking_win.geometry('520x520')
    booking_win.title('Book a Room')
    booking_win.resizable(False, False)

    bg_image = Image.open('hotel.jpg')
    bg_image = bg_image.resize((520, 520), Image.Resampling.LANCZOS)
    bg_photo = ImageTk.PhotoImage(bg_image)

    background_label = tk.Label(booking_win, image=bg_photo)
    background_label.image = bg_photo
    background_label.place(x=0, y=0, relwidth=1, relheight=1)

    content_frame = tk.Frame(booking_win, bg='#ffffff', bd=0, highlightthickness=0)
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    tk.Label(content_frame, text='Book Your Stay', font=('Verdana', 14, 'bold'), bg='#ffffff').grid(row=0, column=0, columnspan=2, pady=(0, 14))

    tk.Label(content_frame, text='Room Type', font=('Verdana', 10, 'bold'), bg='#ffffff').grid(row=1, column=0, sticky='w', pady=6)
    room_type_var = tk.StringVar(value=ROOM_TYPES[0])
    tk.OptionMenu(content_frame, room_type_var, *ROOM_TYPES).grid(row=1, column=1, sticky='ew', padx=6)

    tk.Label(content_frame, text='Check-in Date', font=('Verdana', 10, 'bold'), bg='#ffffff').grid(row=2, column=0, sticky='w', pady=6)
    entry_date = tk.Entry(content_frame)
    entry_date.grid(row=2, column=1, padx=6)
    entry_date.insert(0, 'YYYY-MM-DD')

    tk.Label(content_frame, text='Nights', font=('Verdana', 10, 'bold'), bg='#ffffff').grid(row=3, column=0, sticky='w', pady=6)
    nights_var = tk.IntVar(value=1)
    tk.Spinbox(content_frame, from_=1, to=14, textvariable=nights_var, width=5).grid(row=3, column=1, sticky='w', padx=6)

    tk.Label(content_frame, text='Guests', font=('Verdana', 10, 'bold'), bg='#ffffff').grid(row=4, column=0, sticky='w', pady=6)
    guests_var = tk.IntVar(value=1)
    tk.Spinbox(content_frame, from_=1, to=6, textvariable=guests_var, width=5).grid(row=4, column=1, sticky='w', padx=6)

    tk.Label(content_frame, text='Special Requests', font=('Verdana', 10, 'bold'), bg='#ffffff').grid(row=5, column=0, sticky='nw', pady=6)
    request_text = tk.Text(content_frame, width=28, height=4, wrap='word')
    request_text.grid(row=5, column=1, padx=6)

    booking_status = tk.Label(content_frame, text='', bg='#ffffff', fg='#1b224c', font=('Verdana', 9))
    booking_status.grid(row=6, column=0, columnspan=2, pady=(8, 0))

    def refresh_bookings():
        bookings = get_bookings_by_username(username)
        booking_list.delete(0, tk.END)
        if bookings:
            for booking in bookings:
                booking_list.insert(tk.END, f'{booking[2]} | {booking[3]} | {booking[4]} nights | {booking[5]} guests')
        else:
            booking_list.insert(tk.END, 'No bookings yet.')

    def submit_booking():
        room_type = room_type_var.get()
        checkin = entry_date.get().strip()
        nights = nights_var.get()
        guests = guests_var.get()
        request = request_text.get('1.0', tk.END).strip()

        if not checkin or checkin == 'YYYY-MM-DD':
            messagebox.showwarning('Validation', 'Please enter a valid check-in date.')
            return

        try:
            checkin_date = datetime.datetime.strptime(checkin, '%Y-%m-%d').date()
        except ValueError:
            messagebox.showwarning('Validation', 'Date must be in YYYY-MM-DD format.')
            return

        if checkin_date < datetime.date.today():
            messagebox.showwarning('Validation', 'Please select a future check-in date.')
            return

        if not is_room_available(room_type, checkin):
            messagebox.showerror('Sold Out', f'No {room_type} rooms are available on {checkin}. Please choose another date or room type.')
            return

        if create_booking(username, room_type, checkin, nights, guests, request):
            messagebox.showinfo('Booked', f'Your {room_type} reservation for {checkin} is confirmed. A confirmation receipt has been sent.')
            booking_status.config(text='Booking confirmed! A confirmation receipt has been generated.')
            refresh_bookings()
            request_text.delete('1.0', tk.END)
        else:
            messagebox.showerror('Error', 'Could not complete the booking. Please try again.')

    def close_booking():
        booking_win.destroy()
        parent.deiconify()

    booking_win.protocol('WM_DELETE_WINDOW', close_booking)

    tk.Button(content_frame, text='Reserve Now', command=submit_booking, bg='#ff8c42', fg='white', bd=0, width=20, activebackground='#ffa35a').grid(row=7, column=0, columnspan=2, pady=12)

    tk.Label(content_frame, text='Your Reservations', font=('Verdana', 11, 'bold'), bg='#ffffff').grid(row=8, column=0, columnspan=2, pady=(14, 6), sticky='w')
    booking_list = tk.Listbox(content_frame, width=48, height=6, bd=0, highlightthickness=0, relief='flat')
    booking_list.grid(row=9, column=0, columnspan=2, padx=6)

    refresh_bookings()
