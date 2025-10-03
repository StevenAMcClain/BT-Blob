""" This is a blob loader and triggers. """
__author__ = "Steven A. McClain"
__version__ = "0.1.0"

import os
# import sys

import tkinter as tk
from tkinter import ttk
from tkinter import filedialog

import config as cfg

from blobcomp.blobfiles import BLOB_BASE_DIRECTORY
from blobcomp.buildblob import make_blob, get_blob_file
from blobcomp.unpack import unpack_blob, Unpacker


BUTTON_WIDTH = 7


def do_compile(unpacker: Unpacker, blob_name, force_compile=False) -> bool:
    unpacker.clear_all_tabs()
    unpacker.hide_tabs()
    unpacker.output_writer(f"Compile '{blob_name}'\n")

    if make_blob(unpacker.output_writer, blob_name, force=force_compile):
        blob = get_blob_file(blob_name)
        if blob:
            unpacker.output_writer(f"Build Successful: total size={len(blob)} bytes\n"
                                   f"----------------------------------------------")
            unpack_blob(unpacker, blob)
            unpacker.show_tabs()
            return True
        else:
            unpacker.output_writer("*** after compile: no blob!")
    return False


class CompilerWindow(tk.Toplevel):

    def __init__(self, config: cfg.Config):
        super().__init__()

        self.config = config

        # self.overrideredirect(1)      # Frameless window.
        geometry = config.get('compiler_geometry', '208x378+0+0')
        self.geometry(geometry)
        self.title("Blob Compiler")
        # self.minsize(width=180, height=320)
        # self.maxsize(width=180, height=320)
        # self.resizable(False, False)
        self.iconbitmap('BlobEd.ico')
        # self.config(att            toolwindow=True)
        self.blob = None

    # setup variables.
        f = config.get('blob_name', 'blob')
        self.blob_name_var = tk.StringVar(value=f)

    # create widgets

        self.filename_label = tk.Label(self, text="Name: ", justify=tk.LEFT)
        self.filename_entry = tk.Entry(self, textvariable=self.blob_name_var)
        self.filename_button = tk.Button(self, text='...', command=self.select_blob_name_button_event)

        self.compile_button = ttk.Button(self, text='blob->binb',
                                         command=self.do_compile_button,
                                         width=BUTTON_WIDTH * 2)
        self.unpacker = Unpacker(self)

    # Layout
        row = 1
        self.filename_label.grid(row=row, column=0, sticky=tk.W)
        self.filename_button.grid(row=row, column=1, sticky=tk.W)
        self.filename_entry.grid(row=row, column=2, sticky=tk.EW)
        self.compile_button.grid(row=row, column=3, sticky=tk.W)
        row = row + 1
        self.unpacker.grid(row=row, column=0, columnspan=4, sticky=tk.NSEW)

        self.rowconfigure(1, weight=0)
        self.rowconfigure(2, weight=2)
        self.columnconfigure(2, weight=1)

        opened = config.get('compiler_opened', False)
        if opened:
            self.show()
        else:
            self.hide()

    # Event Handlers.
        self.protocol('WM_DELETE_WINDOW', self.on_closing_window)
        self.filename_entry.bind('<Return>', self.do_compile_button)

        self.do_compile_button()    # Always compile on startup.

    def show(self):
        self.deiconify()    # show window

    def hide(self):
        self.withdraw()     # hide window

    def on_closing_window(self):
        print("CompilerWindow:on_closing_window")
        self.event_generate('<<close_window>>')
        self.hide()

    def select_blob_name_button_event(self):
        print("Select")
        newname = filedialog.askopenfilename(initialdir=BLOB_BASE_DIRECTORY,
                                             title="Select a Blob File",
                                             defaultextension=".blob",
                                             filetypes=(("Blob files", "*.blob"), ("all files", "*.*")))
        if newname:
            basename = os.path.basename(newname)
            name = os.path.splitext(basename)[0]
            self.blob_name_var.set(name)

    def do_compile_button(self, _=None):
        blob_name = self.blob_name_var.get()
        do_compile(self.unpacker, blob_name, True)

        # self.unpacker.clear_all_tabs()
        # self.unpacker.hide_tabs()
        # blob_name = self.blob_name_var.get()
        # self.unpacker.output_writer(f"Compile '{blob_name}'\n")
        #
        # if make_blob(self.unpacker.output_writer, blob_name, force=True):
        #     blob = get_blob_file(blob_name)
        #     if blob:
        #         self.unpacker.output_writer(f"Build Successful: total size={len(blob)} bytes\n"
        #                                     f"----------------------------------------------")
        #         unpack_blob(self.unpacker, blob)
        #         self.unpacker.show_tabs()
        #     else:
        #         self.unpacker.output_writer("*** after compile: no blob!")

    def save_config(self):

        def save_geometry(name, item):
            geometry = item.geometry()
            print(f"save_geometry[{name}]: {geometry}")
            config.set(f'{name}_geometry', geometry)

        print("Compiler: save_config")
        config = self.config
        config.set('blob_name', self.blob_name_var.get())
        save_geometry('compiler', self)
        # config.save()  # Save configuration
        # self.destroy()


# end file: Compiler.py
