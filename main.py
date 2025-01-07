""" This is a blob loader and triggers. """
__all__ = []
__author__ = "Steven A. McClain"
__version__ = "0.1.0"


import os
import sys
# import time

import tkinter as tk
# from tkinter import ttk
# from tkinter import filedialog

import config as cfg

from companel import ComPanel
# from comport import ComPort
# from triggers import Triggers

# from blobcomp.buildblob import get_blob_file
# from blobcomp.blobfiles import BLOB_BASE_DIRECTORY
from blobcomp.compiler import Compiler
from blobcomp.unpack import UnpackWindow    # , process_blob_rxbuff

# from widgets.brightness_widget import BrightnessWidget
# from widgets.flags_widget import FlagWidget


BUTTON_WIDTH = 7


# def get_blob_file(blob_name: str):
#     with (open(binb_filename(blob_name), 'rb') as file):
#         return file.read()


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
            self.port_name = "COM3"   # "COM13"

        self.compiler = Compiler(config)

    # setup variables.
        f = config.get('com_enabled', True)
        self.com_enabled_var = tk.BooleanVar(value=f)

        f = config.get('compiler_opened', False)
        self.compiler_opened_var = tk.BooleanVar(value=f)

        f = config.get('blob_name', 'blob')
        self.blob_name_var = tk.StringVar(value=f)

    # create widgets
        self.companel = ComPanel(self, config, "StarLight", "12:23:23:21:21:21", self.port_name)
        self.comport = self.companel.comport

        self.compiler_check = tk.Checkbutton(self, text="show\ncompiler", variable=self.compiler_opened_var)

        # self.com_enabled_check = tk.Checkbutton(text="comm", variable=self.com_enabled_var)
        #
        # self.filename_label = tk.Label(self, text="Name: ", justify=tk.LEFT)
        # self.filename_entry = tk.Entry(self, textvariable=self.blob_name_var)
        # self.filename_button = tk.Button(self, text='...', command=self.select_blob_name_button_event)
        #
        # self.blac_button = ttk.Button(self, text='BLAC', command=lambda: self.comport.send(b'BLAC'),
        #                               width=BUTTON_WIDTH)
        # self.getb_button = ttk.Button(self, text='GET BLOB', command=self.do_getb, width=BUTTON_WIDTH)
        #
        # self.send_blob_button = ttk.Button(self, text='SEND BLOB',
        #                                    command=self.read_blob_file_button_event,
        #                                    width=BUTTON_WIDTH * 2)
        #
        # self.triggers = Triggers(self, self.comport)
        #
        # self.sphy_flags = FlagWidget(self, "SPHY: ")
        # self.sphy_flags.set_flags_enabled(0x7)
        #
        # self.debug_flags = FlagWidget(self, "Debug:")
        #
        # ib = config.get('brightness', 1.0)
        # self.brightness_widget = BrightnessWidget(self, ib)

    # Layout
        row = 0
        self.compiler_check.grid(row=row, column=2, columnspan=1, sticky=tk.E)
        row = row + 1
        self.companel.grid(row=row, column=0, columnspan=3, sticky=tk.NSEW)
        # row = row + 1
        # self.filename_label.grid(row=row, column=0, sticky=tk.W)
        # self.filename_entry.grid(row=row, column=1, sticky=tk.W)
        # self.filename_button.grid(row=row, column=2, sticky=tk.W)
        # row = row + 1
        # self.com_enabled_check.grid(row=row, column=0, columnspan=2, sticky=tk.W)
        # self.send_blob_button.grid(row=row, column=1, columnspan=1, sticky=tk.W)
        # self.getb_button.grid(row=row, column=2, sticky=tk.W)
        # row = row + 1
        # self.blac_button.grid(row=row, column=0, sticky=tk.W)
        # row = row + 1
        # self.triggers.grid(row=row, column=0, columnspan=6, sticky=tk.W)
        # row = row + 1
        # self.sphy_flags.grid(row=row, column=0, columnspan=3, sticky=tk.EW)
        # row = row + 1
        # self.debug_flags.grid(row=row, column=0)
        # row = row + 1
        # self.brightness_widget.grid(row=row, column=0, columnspan=3, sticky=tk.EW)

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

    # add event handlers.
        self.com_enabled_var.trace_add('write', self.com_enabled_trace)

        # self.brightness_var.trace_add("write", self.update_brightness_event)
        # self.brightness_widget.bind("<<Bright>>", self.update_brightness_event)

        self.compiler_opened_var.trace_add('write', self.compiler_opened_trace)

        self.protocol('WM_DELETE_WINDOW', self.on_closing_event)
        # self.comport.console.window.protocol('WM_DELETE_WINDOW', self.on_closing_event)

        self.unpacker_window = UnpackWindow(config)
        self.unpacker = self.unpacker_window.unpacker

        # self.unpack_window = win = tk.Toplevel()
        # geometry = config.get('bview_geometry', '208x378+0+0')
        # self.unpack_window.geometry(geometry)
        # win.withdraw()     # hide window
        # win.title("Blob Viewer")
        # win.protocol("WM_DELETE_WINDOW", self.on_closing_unpack_window)
        #
        # self.unpacker = Unpacker(self.unpack_window)
        # self.unpacker.pack(fill=tk.BOTH, expand=True)

        # self.sphy_flags.bind('<<Flags>>', self.sphy_flags_event)
        # self.debug_flags.bind('<<Flags>>', self.debug_flags_event)

    # send updates.
    #     self.update_brightness_event()
    # --------------------------------------------------------------------

    def compiler_opened_trace(self, *_):
        # print("compiler opened")
        if self.compiler_opened_var.get():
            print("Open")
            self.compiler.show()
            # self.unpacker_window.show()
        else:
            print("Close")
            self.compiler.hide()
            # self.unpacker_window.hide()

    # def sphy_flags_event(self, _):
    #     b = self.sphy_flags.get_flags_value()
    #     buf = "SPHY" + str(b) + " "
    #     self.comport.send(bytes(buf, 'utf-8'))
    #     print(f"SPHY FLAGS CHANGE: {b}")
    #
    # def debug_flags_event(self, _):
    #     b = self.debug_flags.get_flags_value()
    #     buf = "DEBU" + str(b) + " "
    #     self.comport.send(bytes(buf, 'utf-8'))
    #     print(f"DEBUG FLAGS CHANGE {b}")
    #
    # def do_getb(self):
    #     self.comport.start_save()
    #     self.comport.stop_write()
    #     self.unpacker.clear_all_tabs()
    #     self.unpacker.hide_tabs()
    #     self.comport.send(b'GETB')
    #     time.sleep(0.1)
    #     while self.comport.monitor.is_busy:
    #         print("busy")
    #         time.sleep(0.1)
    #     buff = self.comport.stop_save()
    #     self.comport.start_write()
    #     if buff:
    #         # print(f"do_getb: buff = {buff}")
    #         process_blob_rxbuff(buff, self.unpacker)
    #         self.unpacker_window.show()
    #     else:
    #         print("getb fail.")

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

    def on_closing_event(self):
        def save_geometry(name, item):
            geometry = item.geometry()
            print(f"save_geometry[{name}]: {geometry}")
            config.set(f'{name}_geometry', geometry)

        # def save_comport():
        #     save_geometry('comport', self.comport.monitor.window)
        #     val = self.comport.get_config_str()
        #     config.set('comport', val)

        print("BTBlob: on_closing")

        config = self.config

        # self.brightness_widget.save_config(config)

        config.set('blob_name', self.blob_name_var.get())
        # config.set('brightness', self.brightness_var.get())
        config.set('com_enabled', self.com_enabled_var.get())
        config.set('compiler_opened', self.compiler_opened_var.get())

        save_geometry('root', self)
        save_geometry('unpacker_window', self.unpacker_window.window)

        self.compiler.save_config(config)

        # save_comport()

        config.save()  # Save configuration
        self.compiler.destroy()
        self.companel.monitor.__del__()
        self.destroy()


def run():
    app = App()
    app.mainloop()


if __name__ == '__main__':
    run()

# end file: main.py
