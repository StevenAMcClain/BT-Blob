# flags_widget:  widget for setting a flag mask

import tkinter as tk
from tkinter import ttk


class FlagWidget(ttk.Frame):
    def make_button(self, bl, c):
        tk.Button(self, text=bl, command=lambda: self.button_event(bl)).grid(row=0, column=c)

    def __init__(self, parent, title):
        super().__init__(parent, borderwidth=2, relief=tk.SUNKEN)

        # variables
        self.old_value = 0
        self.flags = [tk.IntVar(value=0), tk.IntVar(value=0), tk.IntVar(value=0), tk.IntVar(value=0),
                      tk.IntVar(value=0), tk.IntVar(value=0), tk.IntVar(value=0), tk.IntVar(value=0)
                      ]

        # create widgets (+ layout and events)

        lab = tk.Label(self, text=title, width=10)
        lab.grid(row=0, column=0)

        button_labels = ['X', '0', '+', '-']

        for c, bl in enumerate(button_labels):
            self.make_button(bl, 1 + c)

        self.cheks = []
        i = 1
        c = 15
        for v in self.flags:
            cb = ttk.Checkbutton(self, variable=v, onvalue=i, offvalue=0, command=self.checks_event, takefocus=False,
                                 width=0)
            cb.grid(row=0, column=c, sticky=tk.E)
            self.cheks.append(cb)
            i = i << 1
            c = c - 1

    def get_flags_value(self):
        v = 0
        for f in self.flags:
            v = v + f.get()
        return v

    def set_flags_value(self, val):
        m = 1
        for f in self.flags:
            f.set(value=m if val & m else 0)
            m = m << 1
        self.checks_event()

    def set_flags_enabled(self, val):
        m = 1
        for chk in self.cheks:
            chk.config(state=tk.NORMAL if val & m else tk.DISABLED)
            m = m << 1
        self.checks_event()

    def checks_event(self):
        self.event_generate("<<Flags>>", when="tail")

    def button_event(self, button_label):
        print(f"Got button event: {button_label}")
        match button_label:
            case 'X':
                self.set_flags_value(255)
            case '+':
                self.set_flags_value(self.old_value)
            case '-':
                self.old_value = self.get_flags_value()
                self.set_flags_value(0)
            case '0':
                self.set_flags_value(0)

# EndFile: flags_widget.py
