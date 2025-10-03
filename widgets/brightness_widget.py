""" File: brightness_widget - Support for brightness adjustment. """
__author__ = "Steven A. McClain"
__version__ = "0.1.0"

import tkinter as tk
from tkinter import ttk

MAX_BRIGHTNESS_NUM = 1024  # 100.0 %


class BrightnessWidget(tk.Frame):

    def __init__(self, parent, initial_value):
        super().__init__(parent, borderwidth=2, relief=tk.SUNKEN)

    # setup variables.
        self.brightness_var = tk.DoubleVar(value=initial_value)

    # create widgets
        self.bright_label = tk.Label(self, text='Brightness:')
        self.bright_scale = ttk.Scale(self, variable=self.brightness_var, from_=0.0, to=1.0, takefocus=True)
        self.bright_value = tk.Label(self, text="0.0", justify=tk.LEFT)

    # Layout
        row = 0
        self.bright_label.grid(row=row, column=0, sticky=tk.W)
        self.bright_scale.grid(row=row, column=1, sticky=tk.EW)
        self.bright_value.grid(row=row, column=2)

        self.columnconfigure(1, weight=1)

    # add event handlers.
        self.brightness_var.trace_add("write", self.update_brightness_event)

    # send updates.
        self.update_brightness_event()
    # --------------------------------------------------------------------

    def get_brightness(self):
        b = self.brightness_var.get()
        return int(b * MAX_BRIGHTNESS_NUM)

    def update_brightness_event(self, *_):   # var, ?, 'write'
        b = self.brightness_var.get()
        self.bright_value['text'] = f"{b:4.4}"
        self.event_generate('<<Bright>>')

    def save_config(self, config):
        config.set('brightness', self.brightness_var.get())

    def enable(self, v=True):
        e = tk.NORMAL if v else tk.DISABLED
        self.bright_label['state'] = e
        self.bright_scale['state'] = e
        self.bright_value['state'] = e

# end file: brightness_widget.py
