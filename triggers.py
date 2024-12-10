# This is a screen for Firing triggers

# import tkinter as tk
from tkinter import ttk

# from blob import build_blob


BUTTON_WIDTH = 7


class Triggers(ttk.Frame):
    def __init__(self, parent, comport):
        super().__init__(parent)

        self.comport = comport

        b1 = ttk.Button(self, text='TRIG1', command=lambda: self.send_com(b'TRIG1 '), width=BUTTON_WIDTH)
        b2 = ttk.Button(self, text='TRIG2', command=lambda: self.send_com(b'TRIG2 '), width=BUTTON_WIDTH)
        b3 = ttk.Button(self, text='TRIG3', command=lambda: self.send_com(b'TRIG3 '), width=BUTTON_WIDTH)
        b4 = ttk.Button(self, text='TRIG4', command=lambda: self.send_com(b'TRIG4 '), width=BUTTON_WIDTH)
        b5 = ttk.Button(self, text='TRIG5', command=lambda: self.send_com(b'TRIG5 '), width=BUTTON_WIDTH)
        b6 = ttk.Button(self, text='TRIG6', command=lambda: self.send_com(b'TRIG6 '), width=BUTTON_WIDTH)
        b7 = ttk.Button(self, text='TRIG7', command=lambda: self.send_com(b'TRIG7 '), width=BUTTON_WIDTH)
        b8 = ttk.Button(self, text='TRIG8', command=lambda: self.send_com(b'TRIG8 '), width=BUTTON_WIDTH)

        b9 = ttk.Button(self, text='QUEU1', command=lambda: self.send_com(b'QUEU1 '), width=BUTTON_WIDTH)
        b10 = ttk.Button(self, text='QUEU2', command=lambda: self.send_com(b'QUEU2 '), width=BUTTON_WIDTH)
        b11 = ttk.Button(self, text='QUEU3', command=lambda: self.send_com(b'QUEU3 '), width=BUTTON_WIDTH)
        b12 = ttk.Button(self, text='QUEU4', command=lambda: self.send_com(b'QUEU4 '), width=BUTTON_WIDTH)
        b13 = ttk.Button(self, text='QUEU5', command=lambda: self.send_com(b'QUEU5 '), width=BUTTON_WIDTH)
        b14 = ttk.Button(self, text='QUEU6', command=lambda: self.send_com(b'QUEU6 '), width=BUTTON_WIDTH)
        b15 = ttk.Button(self, text='QUEU7', command=lambda: self.send_com(b'QUEU7 '), width=BUTTON_WIDTH)
        b16 = ttk.Button(self, text='QUEU8', command=lambda: self.send_com(b'QUEU8 '), width=BUTTON_WIDTH)

        b17 = ttk.Button(self, text='INTR1', command=lambda: self.send_com(b'INTR1 '), width=BUTTON_WIDTH)
        b18 = ttk.Button(self, text='INTR2', command=lambda: self.send_com(b'INTR2 '), width=BUTTON_WIDTH)
        b19 = ttk.Button(self, text='INTR3', command=lambda: self.send_com(b'INTR3 '), width=BUTTON_WIDTH)
        b20 = ttk.Button(self, text='INTR4', command=lambda: self.send_com(b'INTR4 '), width=BUTTON_WIDTH)
        b21 = ttk.Button(self, text='INTR5', command=lambda: self.send_com(b'INTR5 '), width=BUTTON_WIDTH)
        b22 = ttk.Button(self, text='INTR6', command=lambda: self.send_com(b'INTR6 '), width=BUTTON_WIDTH)
        b23 = ttk.Button(self, text='INTR7', command=lambda: self.send_com(b'INTR7 '), width=BUTTON_WIDTH)
        b24 = ttk.Button(self, text='INTR8', command=lambda: self.send_com(b'INTR8 '), width=BUTTON_WIDTH)

        b25 = ttk.Button(self, text='SHOW1', command=lambda: self.send_com(b'SHOW1 '), width=BUTTON_WIDTH)
        b26 = ttk.Button(self, text='SHOW2', command=lambda: self.send_com(b'SHOW2 '), width=BUTTON_WIDTH)
        b27 = ttk.Button(self, text='SHOW3', command=lambda: self.send_com(b'SHOW3 '), width=BUTTON_WIDTH)
        b28 = ttk.Button(self, text='SHOW4', command=lambda: self.send_com(b'SHOW4 '), width=BUTTON_WIDTH)
        b29 = ttk.Button(self, text='SHOW5', command=lambda: self.send_com(b'SHOW5 '), width=BUTTON_WIDTH)
        b30 = ttk.Button(self, text='SHOW6', command=lambda: self.send_com(b'SHOW6 '), width=BUTTON_WIDTH)
        b31 = ttk.Button(self, text='SHOW7', command=lambda: self.send_com(b'SHOW7 '), width=BUTTON_WIDTH)
        b32 = ttk.Button(self, text='SHOW8', command=lambda: self.send_com(b'SHOW8 '), width=BUTTON_WIDTH)

        b1.grid(row=0, column=0)
        b2.grid(row=1, column=0)
        b3.grid(row=2, column=0)
        b4.grid(row=3, column=0)
        b5.grid(row=4, column=0)
        b6.grid(row=5, column=0)
        b7.grid(row=6, column=0)
        b8.grid(row=7, column=0)

        b9.grid(row=0, column=1)
        b10.grid(row=1, column=1)
        b11.grid(row=2, column=1)
        b12.grid(row=3, column=1)
        b13.grid(row=4, column=1)
        b14.grid(row=5, column=1)
        b15.grid(row=6, column=1)
        b16.grid(row=7, column=1)

        b17.grid(row=0, column=2)
        b18.grid(row=1, column=2)
        b19.grid(row=2, column=2)
        b20.grid(row=3, column=2)
        b21.grid(row=4, column=2)
        b22.grid(row=5, column=2)
        b23.grid(row=6, column=2)
        b24.grid(row=7, column=2)

        b25.grid(row=0, column=3)
        b26.grid(row=1, column=3)
        b27.grid(row=2, column=3)
        b28.grid(row=3, column=3)
        b29.grid(row=4, column=3)
        b30.grid(row=5, column=3)
        b31.grid(row=6, column=3)
        b32.grid(row=7, column=3)

    def send_com(self, msg):
        print(f"do_send: '{msg}'")
        self.comport.send(bytes(msg))


# EndFile: rgb_picker.py
