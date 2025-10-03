""" This is a blob loader and triggers. """
__all__ = []
__author__ = "Steven A. McClain"
__version__ = "0.1.0"


import sys
import tkinter as tk

import config as cfg

from blobcomp.compilerwindow import CompilerWindow
from companel import ComPanel


class App(tk.Tk):
    """ main app entry point """

    def __init__(self):
        super().__init__()

        self.title("StarLight")

        cfg_name = sys.argv[1] if len(sys.argv) >= 2 else 'BTBlob'

        self.config = config = cfg.Config(cfg_name)  # Read configuration

        # self.overrideredirect(1)      # Frameless window.
        geometry = config.get('root_geometry', '208x378+0+0')
        self.geometry(geometry)
        # self.minsize(width=180, height=320)
        # self.maxsize(width=180, height=320)
        # self.resizable(False, False)
        self.iconbitmap('BlobEd.ico')

        # self.port_name = '28:CD:C1:0E:BB:54'
        # self.port_name = '28:CD:C1:0E:BB:53'
        # self.port_name = '28:CD:C1:11:C2:66'
        self.port_name = '28:CD:C1:11:C2:64'
        # if os.name == 'posix':
        #     self.port_name = "/dev/rfcomm2"
        # else:
        #     self.port_name = "COM3"   # "COM13"

        self.compiler = CompilerWindow(config)

    # setup variables.
        f = config.get('compiler_opened', False)
        self.compiler_opened_var = tk.BooleanVar(value=f)

    # create widgets
        self.compiler_check = tk.Checkbutton(self, text="show\ncompiler", variable=self.compiler_opened_var)

        self.companel = ComPanel(self, 'tab1', config, "StarLight", self.port_name)
    # layout
        row = 0
        self.compiler_check.grid(row=row, column=2, columnspan=1, sticky=tk.E)
        row = row + 1
        self.companel.grid(row=row, column=0, columnspan=3, sticky=tk.NSEW)

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

    # add event handlers.
        self.compiler.bind('<<close_window>>', self.compiler_close_event)
        self.compiler_opened_var.trace_add('write', self.compiler_opened_trace)
        self.protocol('WM_DELETE_WINDOW', self.on_closing_event)

    # --------------------------------------------------------------------
    def compiler_close_event(self, *_):
        self.compiler_opened_var.set(False)

    def compiler_opened_trace(self, *_):
        if self.compiler_opened_var.get():
            print("compiler_opened_trace: Open")
            self.compiler.show()
        else:
            print("compiler_opened_trace: Close")
            self.compiler.hide()

    def on_closing_event(self):
        def save_geometry(name, item):
            geometry = item.geometry()
            print(f"save_geometry[{name}]: {geometry}")
            config.set(f'{name}_geometry', geometry)

        print("BTBlob: on_closing")

        config = self.config

        config.set('compiler_opened', self.compiler_opened_var.get())

        save_geometry('root', self)

        self.compiler.save_config()
        self.companel.save_config()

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
