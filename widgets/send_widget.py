# File: send_widget.py  -- companel send widget
__author__ = "Steven A. McClain"
__version__ = "0.1.0"


import tkinter as tk
from tkinter import ttk
from tkinter import filedialog

from blobcomp.blobfiles import BLOB_BASE_DIRECTORY, binb_filename
from blobcomp.compilerwindow import do_compile

BUTTON_WIDTH = 14


def get_blob_file(blob_name: str):
    with (open(binb_filename(blob_name), 'rb') as file):
        return file.read()


class SendWidget(tk.Frame):
    """ controls for one device on com port """

    def __init__(self, parent,  base, config, comport, unpacker, *args, **kwargs):
        super().__init__(parent, *args, relief=tk.SUNKEN, bd=2, **kwargs)

        self.comport = comport
        self.unpacker = unpacker

    # vars
        name = config.get(base + '_blob_name', 'blob')
        self.blob_name_var = tk.StringVar(value=name)

        fc = config.get(base + '_force_compile', False)
        self.force_compile_var = tk.BooleanVar(value=fc)

    # widgets
        self.filename_label = tk.Label(self, text="Name: ", justify=tk.LEFT)
        self.filename_entry = tk.Entry(self, textvariable=self.blob_name_var)
        self.filename_button = tk.Button(self, text='...', command=self.select_blob_name_button_event)
        self.force_compile_check = tk.Checkbutton(self, text='force\ncompile', variable=self.force_compile_var)
        self.send_blob_button = ttk.Button(self, text=' SEND BLOB',
                                           command=self.send_blob_file_event,
                                           width=BUTTON_WIDTH)
    # layout
        row = 0
        self.send_blob_button.grid(row=row, column=0, sticky=tk.EW)
        self.filename_label.grid(row=row, column=1)
        self.filename_entry.grid(row=row, column=2, sticky=tk.EW)
        self.filename_button.grid(row=row, column=3)
        self.force_compile_check.grid(row=row, column=4, sticky=tk.SE)

        self.grid_columnconfigure(2, weight=1)

    def select_blob_name_button_event(self):
        print("Select")
        newname = filedialog.askopenfilename(initialdir=BLOB_BASE_DIRECTORY, title="Select a Blob File",
                                             filetypes=(("Blob files", "*.blob"), ("all files", "*.*")))
        self.blob_name_var.set(newname)

    def send_blob_file_event(self):
        blob_name = self.blob_name_var.get()
        force_compile = self.force_compile_var.get()
        print(f"send_blob_file_event: {force_compile=}")
        if do_compile(self.unpacker, blob_name, force_compile):
            blob = get_blob_file(blob_name)
            if blob:
                print(f"sending blob '{blob_name} {len(blob)=},\n\t[{blob[:20]}].\n\t[{blob[-20:]}].")
                self.comport.send(blob)
                self.event_generate("<<update_info>>")
            else:
                print("read_blob_file_button: no blob!")
        else:
            print("send_blob_file_event: Compile failed.")


# end file: send_widget.py
