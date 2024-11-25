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
from buildblob import make_blob, get_blob_file, BLOB_BASE_DIRECTORY

import config as cfg

BUTTON_WIDTH = 7


class App(tk.Tk):
    """ main app entry point """

    def __init__(self):
        super().__init__()

        cfg_name = sys.argv[1] if len(sys.argv) >= 2 else 'BTBlob'

        self.config = config = cfg.Config(cfg_name)  # Read configuration

        # self.overrideredirect(1)      # Frameless window.
        geometry = config.get('root_geometry', '250x300+0+0')
        self.geometry(geometry)
        self.minsize(width=180, height=320)
        self.maxsize(width=180, height=320)
        self.resizable(False, False)
        self.iconbitmap('BlobEd.ico')
        # self.config(att            toolwindow=True)
        self.blob = None

        if os.name == 'posix':
            self.port_name = "/dev/rfcomm2"
        else:
            self.port_name = "COM3"

        self.comport = ComPort(self.port_name, True)

    # setup variables.
        b = config.get('brightness', 1.0)
        self.brightness_var = tk.DoubleVar(value=b)

        f = config.get('force_compile', False)
        self.force_compile_var = tk.BooleanVar(value=f)

    # create widgets
        self.triggers = Triggers(self, self.comport)

        f = config.get('blob_name', 'blob')
        self.blob_name = tk.StringVar(value=f)
        self.filename_entry = tk.Entry(textvariable=self.blob_name)
#        self.blob_name.set("test")

        self.filename_button = tk.Button(text='...', command=self.select_blob_name_button)
        self.force_compile_check = tk.Checkbutton(text="force", variable=self.force_compile_var)
        self.blac_button = ttk.Button(self, text='BLAC',
                                           command=self.blac_button,
                                           width=BUTTON_WIDTH)

        self.send_blob_button = ttk.Button(self, text='SEND BLOB',
                                           command=self.read_blob_file_button,
                                           width=BUTTON_WIDTH * 2)

        self.bright_scale = ttk.Scale(self, variable=self.brightness_var, from_=0.0, to=1.0, takefocus=True)
        self.bright_value = tk.Label(self, text="0.0", justify=tk.LEFT)

    # Layout
        self.filename_entry.grid(row=0, column=0, sticky=tk.W)
        self.filename_button.grid(row=0, column=2, sticky=tk.W)

        self.force_compile_check.grid(row=1, column=0, columnspan=2, sticky=tk.W)
        self.send_blob_button.grid(row=2, column=0, columnspan=2, sticky=tk.W)
        self.blac_button.grid(row=2, column=1, sticky=tk.W)

        self.triggers.grid(row=3, column=0, columnspan=2, sticky=tk.W)
        self.bright_scale.grid(row=4, column=0, columnspan=2, sticky=tk.EW)
        self.bright_value.grid(row=5, column=0)

    # add event handlers.
        self.brightness_var.trace_add("write", self.update_brightness_event)

        self.protocol('WM_DELETE_WINDOW', self.on_closing)
        self.comport.console.window.protocol('WM_DELETE_WINDOW', self.on_closing)

    def get_brightness(self):
        return self.brightness_var.get()

    def update_brightness_event(self, *_):   # var, ?, 'write'
        b = self.get_brightness()
        self.bright_value.config(text=f"{b:4.4}")

        buf = "BRIG" + str(int(b*100)) + " "
        self.comport.send(bytes(buf, 'utf-8'))

    def select_blob_name_button(self):
        print("Select")
        self.blob_name = filedialog.askopenfilename(initialdir=BLOB_BASE_DIRECTORY, title="Select a Blob File",
                                                    filetypes=(("Blob files", "*.blob"), ("all files", "*.*")))

    def blac_button(self):
        self.comport.send(b'BLAC')

    def read_blob_file_button(self):
        blob_name = self.blob_name.get()
        if make_blob(blob_name, force=True):
            blob = get_blob_file(blob_name)
            if blob:
                # print(f"sending blob '{blob_name} {len(blob)=},\n\t[{blob[:20]}].\n\t[{blob[-20:]}].")
                self.comport.send(blob)
            else:
                print("read_blob_file_button: no blob!")

    def on_closing(self):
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

        config.set('blob_name', self.blob_name.get())
        config.set('brightness', self.brightness_var.get())
        config.set('force_compile', self.force_compile_var.get())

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
