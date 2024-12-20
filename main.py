""" This is a blob loader and triggers. """
__all__ = []
__author__ = "Steven A. McClain"
__version__ = "0.1.0"


import sys

import tkinter as tk
from tkinter import ttk
from tkinter import filedialog

import os
from comport import ComPort

from triggers import Triggers
from buildblob import make_blob, get_blob_file
from blobfiles import BLOB_BASE_DIRECTORY

import config as cfg

BUTTON_WIDTH = 7


class App(tk.Tk):
    """ main app entry point """

    def __init__(self):
        super().__init__()

        cfg_name = sys.argv[1] if len(sys.argv) >= 2 else 'BTBlob'

        self.config = config = cfg.Config(cfg_name)  # Read configuration

        # self.overrideredirect(1)      # Frameless window.
        geometry = config.get('root_geometry', '208x378+0+0')
        self.geometry(geometry)
        # self.minsize(width=180, height=320)
        # self.maxsize(width=180, height=320)
        # self.resizable(False, False)
        self.iconbitmap('BlobEd.ico')
        # self.config(att            toolwindow=True)
        self.blob = None

        if os.name == 'posix':
            self.port_name = "/dev/rfcomm2"
        else:
            self.port_name = "COM13"

        self.comport = ComPort(self.port_name, True)

        if not self.comport.is_open:
            exit(1)

        geometry = config.get('comport_geometry', '289x378+208+0')
        self.comport.console.window.geometry(geometry)

    # setup variables.
        f = config.get('com_enabled', True)
        self.com_enabled_var = tk.BooleanVar(value=f)

        f = config.get('send_string', '')
        self.send_string_var = tk.StringVar(value=f)

        f = config.get('blob_name', 'blob')
        self.blob_name_var = tk.StringVar(value=f)

        f = config.get('brightness', 1.0)
        self.brightness_var = tk.DoubleVar(value=f)

        f = config.get('force_compile', False)
        self.force_compile_var = tk.BooleanVar(value=f)

    # create widgets
        self.com_enabled_check = tk.Checkbutton(text="comm", variable=self.com_enabled_var)

        self.send_string_label = tk.Label(self, text="Send: ", justify=tk.LEFT)
        self.send_string_entry = tk.Entry(textvariable=self.send_string_var)
        self.send_string_button = tk.Button(text='->', command=self.send_string_button_event)

        self.filename_label = tk.Label(self, text="Name: ", justify=tk.LEFT)
        self.filename_entry = tk.Entry(textvariable=self.blob_name_var)
        self.filename_button = tk.Button(text='...', command=self.select_blob_name_button_event)

        self.force_compile_check = tk.Checkbutton(text="force", variable=self.force_compile_var)

        self.blac_button = ttk.Button(self, text='BLAC', command=lambda: self.comport.send(b'BLAC'), width=BUTTON_WIDTH)
        self.upda_button = ttk.Button(self, text='UPDA', command=lambda: self.comport.send(b'UPDA'), width=BUTTON_WIDTH)

        self.send_blob_button = ttk.Button(self, text='SEND BLOB',
                                           command=self.read_blob_file_button_event,
                                           width=BUTTON_WIDTH * 2)

        self.triggers = Triggers(self, self.comport)

        self.bright_scale = ttk.Scale(self, variable=self.brightness_var, from_=0.0, to=1.0, takefocus=True)
        self.bright_value = tk.Label(self, text="0.0", justify=tk.LEFT)

    # Layout
        row = 1
        self.com_enabled_check.grid(row=row, column=0, columnspan=2, sticky=tk.W)
        row = row + 1
        self.send_string_label.grid(row=row, column=0, columnspan=2, sticky=tk.W)
        self.send_string_entry.grid(row=row, column=1, columnspan=2, sticky=tk.W)
        self.send_string_button.grid(row=row, column=2, columnspan=2, sticky=tk.W)
        row = row + 1
        self.filename_label.grid(row=row, column=0, sticky=tk.W)
        self.filename_entry.grid(row=row, column=1, sticky=tk.W)
        self.filename_button.grid(row=row, column=2, sticky=tk.W)
        row = row + 1
        self.force_compile_check.grid(row=row, column=0, columnspan=1, sticky=tk.W)
        self.send_blob_button.grid(row=row, column=1, columnspan=1, sticky=tk.W)
        row = row + 1
        # self.blac_button.grid(row=row, column=0, sticky=tk.W)
        # self.upda_button.grid(row=row, column=1, sticky=tk.W)
        self.blac_button.grid(row=row, column=0, columnspan=1, sticky=tk.W)
        self.upda_button.grid(row=row, column=1, columnspan=1, sticky=tk.W)
        row = row + 1
        self.triggers.grid(row=row, column=0, columnspan=5, sticky=tk.W)
        row = row + 1
        self.bright_scale.grid(row=row, column=0, columnspan=2, sticky=tk.EW)
        row = row + 1
        self.bright_value.grid(row=row, column=0)

    # add event handlers.
        self.com_enabled_var.trace_add('write', self.com_enabled_trace)
        self.send_string_entry.bind('<Return>', self.send_string_button_event2)

        self.brightness_var.trace_add("write", self.update_brightness_event)

        self.protocol('WM_DELETE_WINDOW', self.on_closing_event)
        self.comport.console.window.protocol('WM_DELETE_WINDOW', self.on_closing_event)

    # send updates.
        self.update_brightness_event()

    def com_enabled_trace(self, *_):
        ce = self.com_enabled_var.get()
        print(f"Traced variable {ce}")
        if ce:
            try:
                self.comport.port.open()
            except:  # SerialException:
                print("SerialException")
                try:
                    self.comport.port.open()
                except:  # SerialException:
                    self.com_enabled_var.set(False)
        else:
            self.comport.port.close()

    def get_brightness(self):
        return self.brightness_var.get()

    def update_brightness_event(self, *_):   # var, ?, 'write'
        b = self.get_brightness()
        self.bright_value.config(text=f"{b:4.4}")

        buf = "BRIG" + str(int(b*100)) + " "
        self.comport.send(bytes(buf, 'utf-8'))

    def select_blob_name_button_event(self):
        print("Select")
        newname = filedialog.askopenfilename(initialdir=BLOB_BASE_DIRECTORY, title="Select a Blob File",
                                             filetypes=(("Blob files", "*.blob"), ("all files", "*.*")))
        self.blob_name_var.set(newname)

    def send_string_button_event(self):
        v = self.send_string_var.get()
        print(f"send_string: {v}")
        self.comport.send(bytes(v + ' ', 'utf-8'))

    def send_string_button_event2(self, _):
        self.send_string_button_event()

    def read_blob_file_button_event(self):
        do_force = self.force_compile_var.get()
        blob_name = self.blob_name_var.get()
        if make_blob(blob_name, force=do_force):
            blob = get_blob_file(blob_name)
            if blob:
                # print(f"sending blob '{blob_name} {len(blob)=},\n\t[{blob[:20]}].\n\t[{blob[-20:]}].")
                self.comport.send(blob)
            else:
                print("read_blob_file_button: no blob!")

    def on_closing_event(self):
        def save_geometry(name, item):
            geometry = item.geometry()
            print(f"save_geometry[{name}]: {geometry}")
            config.set(f'{name}_geometry', geometry)

        def save_comport():
            save_geometry('comport', self.comport.console.window)
            val = self.comport.save()
            config.set('comport', val)

        print("BTBlob: on_closing")

        config = self.config

        config.set('blob_name', self.blob_name_var.get())
        config.set('brightness', self.brightness_var.get())
        config.set('force_compile', self.force_compile_var.get())
        config.set('send_string', self.send_string_var.get())
        config.set('com_enabled', self.com_enabled_var.get())

        save_geometry('root', self)

        save_comport()
        config.save()  # Save configuration
        self.comport.__del__()
        self.destroy()


def run():
    app = App()
    app.mainloop()


if __name__ == '__main__':
    run()

# end file: main.py
