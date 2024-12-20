""" File: comport.py --- handles updating LEDs """

import serial
import serial.tools.list_ports as lp

import threading
import time

import tkinter as tk
from tkinter.scrolledtext import ScrolledText


MAX_LINES = 100


def get_port_list():
    port_list = []
    for cp in lp.comports():
        port_list.append(f"{cp.name}")
    return port_list


class Console:
    def __init__(self, comport):
        self.window = tk.Toplevel()
        self.window.geometry('660x400+8+400')
        self.comport_name = comport
        self.set_title(True)
        self.window.iconbitmap('BlobEd.ico')
        self.text = ScrolledText(self.window, bg="black", fg="white")
        self.text.pack(side=tk.TOP, expand=True, fill=tk.BOTH)

        self.window.bind("<Double-1>", self.handle_double_click)

    def set_title(self, opened):
        status = 'Opened' if opened else 'Closed'
        self.window.title(f"{self.comport_name} - {status}")

    def handle_double_click(self, _):
        self.text.delete(1.0, tk.END)

    def write(self, msg):
        self.text.insert(tk.END, msg)
        self.text.see(tk.END)

        num_lines = len(self.text.get('0.0', 'end').split('\r\n'))

        if num_lines > MAX_LINES:
            self.text.delete('1.0', f'{num_lines - MAX_LINES}.5 linestart')

        self.text.update()
        self.text.update_idletasks()


class ComPort:
    def __init__(self, port_name, open_console=False):
        self.port_name = port_name
        self.is_open = False
        print(f"Opening comm port '{self.port_name}'")
        try:
            self.port = serial.Serial(self.port_name, baudrate=115200)
        except Exception as e:
            print(f"*** ComPort error : can't open {port_name} {e}")
        else:
            print("open comm else.")
            if open_console:
                self.console = Console(self.port_name)
                self.console_running = True
                self.thread = threading.Thread(target=self.show_input, name='show_input')
                self.thread.start()
                self.is_open = True
            else:
                self.console = None

    def __del__(self):
        print("Comport: del")
        if self.port:
            self.port.close()

        if self.thread:
            self.console_running = False
            self.thread.join()

    def send(self, data: bytes):
        if self.port:
            self.port.write(data)
            self.port.flushOutput()

    def show_input(self):
        print("show_input: starts.")
        was_closed = True
        while self.console_running:
            if self.port.is_open:
                if was_closed:
                    self.console.set_title(True)
                    was_closed = False
                bytes_ready = self.port.in_waiting
                if bytes_ready:
                    b = self.port.read(size=bytes_ready)
                    self.console.write(b)
            else:
                self.console.set_title(False)
                was_closed = True
            time.sleep(0.1)
        # print("show_input: ends.")

    def save(self) -> str:
        return self.port_name + str(self.port.get_settings())

# EndFile: comport.py
