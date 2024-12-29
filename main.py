""" This is a blob loader and triggers. """
__all__ = []
__author__ = "Steven A. McClain"
__version__ = "0.1.0"


import os
import sys
import time

import tkinter as tk
from tkinter import ttk
from tkinter import filedialog

import config as cfg

from widgets.brightness_widget import BrightnessWidget
from comport import ComPort

from widgets.flags_widget import FlagWidget

from triggers import Triggers
from blobfiles import BLOB_BASE_DIRECTORY, binb_filename

from blobcomp.unpack import Unpacker, unpack_blob

BUTTON_WIDTH = 7


def process_blob_rxbuff(buff, up):
    if len(buff):
        front = buff[0][:8]
        if front == b'BLOB0.2a':
            rest = buff[0][8:]
            out = [(rest[i:i + 2]) for i in range(0, len(rest), 2)]
            out2 = [int(x, 16) for x in out]
            lenb = (int(len(out2) / 4)).to_bytes(4, 'little')
            chek = sum(out2)
            out2b = front + lenb + bytes(out2) + chek.to_bytes(4, 'little')
            up.clear_all_tabs()
            if unpack_blob(up.writers, out2b):
                up.show_tabs()
            print(out2b)
        else:
            print(f"Invalid front: expected b'BLOB0.2a', got '{front}'")
    # bytes(flatten(buff))
    # print("here")


def get_blob_file(blob_name: str):
    with (open(binb_filename(blob_name), 'rb') as file):
        return file.read()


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
            self.port_name = "COM16"   # "COM13"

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

    # create widgets
        self.com_enabled_check = tk.Checkbutton(text="comm", variable=self.com_enabled_var)

        self.send_string_label = tk.Label(self, text="Send: ", justify=tk.LEFT)
        self.send_string_entry = tk.Entry(textvariable=self.send_string_var)
        self.send_string_button = tk.Button(text='->', command=self.send_string_button_event)

        self.filename_label = tk.Label(self, text="Name: ", justify=tk.LEFT)
        self.filename_entry = tk.Entry(textvariable=self.blob_name_var)
        self.filename_button = tk.Button(text='...', command=self.select_blob_name_button_event)

        self.blac_button = ttk.Button(self, text='BLAC', command=lambda: self.comport.send(b'BLAC'), width=BUTTON_WIDTH)
        self.upda_button = ttk.Button(self, text='UPDA', command=lambda: self.comport.send(b'UPDA'), width=BUTTON_WIDTH)
        self.getb_button = ttk.Button(self, text='GET BLOB', command=self.do_getb, width=BUTTON_WIDTH)

        self.send_blob_button = ttk.Button(self, text='SEND BLOB',
                                           command=self.read_blob_file_button_event,
                                           width=BUTTON_WIDTH * 2)

        self.triggers = Triggers(self, self.comport)

        self.sphy_flags = FlagWidget(self, "SPHY: ")
        self.debug_flags = FlagWidget(self, "Debug:")

        ib = config.get('brightness', 1.0)
        self.brwid = BrightnessWidget(self, ib)

    # Layout
        row = 1
        self.com_enabled_check.grid(row=row, column=0, columnspan=2, sticky=tk.W)
        row = row + 1
        self.send_string_label.grid(row=row, column=0, columnspan=1, sticky=tk.W)
        self.send_string_entry.grid(row=row, column=1, columnspan=2, sticky=tk.W)
        self.send_string_button.grid(row=row, column=3, columnspan=1, sticky=tk.W)
        row = row + 1
        self.filename_label.grid(row=row, column=0, sticky=tk.W)
        self.filename_entry.grid(row=row, column=1, sticky=tk.W)
        self.filename_button.grid(row=row, column=2, sticky=tk.W)
        row = row + 1
        self.send_blob_button.grid(row=row, column=0, columnspan=1, sticky=tk.W)
        self.getb_button.grid(row=row, column=1, sticky=tk.W)
        row = row + 1
        self.blac_button.grid(row=row, column=0, sticky=tk.W)
        self.upda_button.grid(row=row, column=1, sticky=tk.W)
        row = row + 1
        self.triggers.grid(row=row, column=0, columnspan=6, sticky=tk.W)
        row = row + 1
        self.sphy_flags.grid(row=row, column=0, columnspan=3, sticky=tk.EW)
        row = row + 1
        self.debug_flags.grid(row=row, column=0)
        row = row + 1
        self.brwid.grid(row=row, column=0, columnspan=3, sticky=tk.EW)

    # add event handlers.
        self.com_enabled_var.trace_add('write', self.com_enabled_trace)
        self.send_string_entry.bind('<Return>', self.send_string_button_event2)

        # self.brightness_var.trace_add("write", self.update_brightness_event)
        self.brwid.bind("<<Bright>>", self.update_brightness_event)

        self.protocol('WM_DELETE_WINDOW', self.on_closing_event)
        self.comport.console.window.protocol('WM_DELETE_WINDOW', self.on_closing_event)

        self.unpack_window = win = tk.Toplevel()
        geometry = config.get('bview_geometry', '208x378+0+0')
        self.unpack_window.geometry(geometry)
        win.withdraw()     # hide window
        win.title("Blob Viewer")
        win.protocol("WM_DELETE_WINDOW", self.on_closing_unpack_window)

        self.unpacker = Unpacker(self.unpack_window)
        self.unpacker.pack(fill=tk.BOTH, expand=True)

        self.sphy_flags.bind('<<Flags>>', self.sphy_flags_event)
        self.debug_flags.bind('<<Flags>>', self.debug_flags_event)

    # send updates.
        self.update_brightness_event()
    # --------------------------------------------------------------------

    def sphy_flags_event(self, _):
        b = self.sphy_flags.get_flags_value()
        buf = "SPHY" + str(b) + " "
        self.comport.send(bytes(buf, 'utf-8'))
        print(f"SPHY FLAGS CHANGE: {b}")

    def debug_flags_event(self, _):
        b = self.debug_flags.get_flags_value()
        buf = "DEBU" + str(b) + " "
        self.comport.send(bytes(buf, 'utf-8'))
        print(f"DEBUG FLAGS CHANGE {b}")

    def on_closing_unpack_window(self):
        print("CLOSE WINDOW")
        self.unpack_window.withdraw()    # hide window

    def do_getb(self):
        self.comport.start_save()
        self.comport.stop_write()
        self.unpacker.clear_all_tabs()
        self.unpacker.hide_tabs()
        self.comport.send(b'GETB')
        time.sleep(0.1)
        while self.comport.is_busy:
            print("busy")
            time.sleep(0.1)
        buff = self.comport.stop_save()
        self.comport.start_write()
        if buff:
            # print(f"do_getb: buff = {buff}")
            process_blob_rxbuff(buff, self.unpacker)
            self.unpack_window.deiconify()     # show window
        else:
            print("getb fail.")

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

    def update_brightness_event(self, *_):   # var, ?, 'write'
        b = self.brwid.get_brightness()
        # b = self.get_brightness()
        # self.bright_value.config(text=f"{b:4.4}")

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
        blob_name = self.blob_name_var.get()
        blob = get_blob_file(blob_name)
        if blob:
            print(f"sending blob '{blob_name} {len(blob)=},\n\t[{blob[:20]}].\n\t[{blob[-20:]}].")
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
            val = self.comport.get_config_str()
            config.set('comport', val)

        print("BTBlob: on_closing")

        config = self.config

        self.brwid.save_config(config)

        config.set('blob_name', self.blob_name_var.get())
        # config.set('brightness', self.brightness_var.get())
        config.set('send_string', self.send_string_var.get())
        config.set('com_enabled', self.com_enabled_var.get())

        save_geometry('root', self)
        save_geometry('bview', self.unpack_window)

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
