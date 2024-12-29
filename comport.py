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
        self.lock = threading.Lock()
        self.do_write = True
        self.do_save = False
        self.saved = []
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
        self.lock.acquire()
        if self.do_save:
            self.saved.extend([msg])

        if self.do_write:
            self.text.insert(tk.END, msg)
            self.text.see(tk.END)

            num_lines = len(self.text.get('0.0', 'end').split('\r\n'))

            if num_lines > MAX_LINES:
                self.text.delete('1.0', f'{num_lines - MAX_LINES}.5 linestart')

            self.text.update()
            self.text.update_idletasks()
        self.lock.release()

    def start_save(self):
        self.lock.acquire()
        if not self.do_save:
            self.saved = []
            self.do_save = True
        else:
            print("save already started.")
        self.lock.release()

    def stop_save(self):
        self.lock.acquire()
        self.do_save = False
        self.lock.release()
        return self.saved

    def start_write(self):
        self.lock.acquire()
        self.do_write = True
        self.lock.release()

    def stop_write(self):
        self.lock.acquire()
        self.do_write = False
        self.lock.release()


class ComPort:
    def __init__(self, port_name, open_console=False):
        self.port_name = port_name
        self.is_open = False
        self.is_busy = False
        self.is_changed = False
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
                    self.is_busy = True
                    # print("IS BUSY")
                    b = self.port.read(size=bytes_ready)
                    self.console.write(b)
                else:
                    # print("NOT BUSY")
                    self.is_busy = False
            else:
                self.console.set_title(False)
                was_closed = True

            self.is_changed = False
            time.sleep(0.1)

        # print("show_input: ends.")

    def get_config_str(self) -> str:
        return self.port_name + str(self.port.get_settings())

    def wait_changed(self):
        while self.is_changed:
            time.sleep(0.1)

    def set_changed(self):
        self.is_changed = True
        self.wait_changed()

    def start_save(self):
        self.console.start_save()
        self.set_changed()

    def stop_save(self):
        buf = self.console.stop_save()
        self.set_changed()
        return buf

    def start_write(self):
        self.console.start_write()
        self.set_changed()

    def stop_write(self):
        self.console.stop_write()
        self.set_changed()

# EndFile: comport.py
