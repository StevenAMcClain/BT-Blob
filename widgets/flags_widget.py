# flags_widget:  widget for setting a flag mask

import tkinter as tk
from tkinter import ttk


class FlagWidget(ttk.Frame):
    def make_button(self, bl, c):
        button = tk.Button(self, text=bl, command=lambda: self.button_event(bl))
        button.grid(row=0, column=c)
        return button

    def __init__(self, parent, title, buttons=8):
        super().__init__(parent, borderwidth=2, relief=tk.SUNKEN)
    # variables
        self.num_buttons = buttons
        self.is_enabled = True          # Overall widget enable.
        self.enabled_flags = (1 << buttons) - 1   # Individual check boxes that are enabled.
        self.old_enabled_flags = 0      # Old individual check boxes that are enabled. (Before disable).
        self.old_value = 0
        self.flags = [tk.IntVar(value=0) for _ in range(buttons)]

    # create widgets (+ layout and events)

        self.label = tk.Label(self, text=title, width=10)
        self.label.grid(row=0, column=0)

        button_labels = ['X', '0', '+', '-']
        self.buttons = []
        for c, bl in enumerate(button_labels):
            self.buttons.append(self.make_button(bl, 1 + c))

        self.checks = []
        i = 1
        c = 8 + self.num_buttons  # 15
        for v in self.flags:
            cb = tk.Checkbutton(self, variable=v, onvalue=i, offvalue=0,
                                command=self.checks_event, takefocus=False, width=0)
            cb.grid(row=0, column=c, sticky=tk.E)
            self.checks.append(cb)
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

    def set_flags_enabled(self, enable_mask):
        mask = 1
        for chk in self.checks:
            chk.config(state=(tk.NORMAL if enable_mask & mask else tk.DISABLED))
            mask <<= 1
        self.enabled_flags = enable_mask
        self.checks_event()

    def checks_event(self):
        self.event_generate("<<Flags>>", when="tail")

    def button_event(self, button_label):
        print(f"Got button event: {button_label}")
        match button_label:
            case 'X':
                self.set_flags_value(self.enabled_flags)
            case '+':
                self.set_flags_value(self.old_value)
            case '-':
                self.old_value = self.get_flags_value()
                self.set_flags_value(0)
            case '0':
                self.set_flags_value(0)

    def enable(self, enable=True):
        if enable != self.is_enabled:
            state_value = tk.NORMAL if enable else tk.DISABLED

            self.label['state'] = state_value

            for button in self.buttons:
                button['state'] = state_value

            if enable:
                self.set_flags_enabled(self.old_enabled_flags)
            else:
                self.old_enabled_flags = self.enabled_flags
                self.set_flags_enabled(0)
            self.is_enabled = enable

# EndFile: flags_widget.py
