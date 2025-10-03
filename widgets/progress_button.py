# File: progress_button.py

import tkinter as tk
from tkinter import ttk


class ProgressButton(tk.Frame):
    def set_text(self, text):
        self.button.config(text=text)

    def show_button(self):
        self.button.grid(row=0, column=0, sticky=tk.NSEW, padx=3)

    def hide_button(self):
        self.button.grid_forget()

    def show_progress(self):
        self.progress.grid(row=0, column=0, sticky=tk.NSEW, padx=3, pady=2)

    def hide_progress(self):
        self.progress.grid_forget()

    def __init__(self, parent, text, width, command, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)

        self.command = command
        self.is_hidden = False
        self.in_progress = False
        self.button = tk.Button(self, width=width, height=1, text=text, command=self.start)
        self.progress = ttk.Progressbar(self, orient=tk.HORIZONTAL, mode='indeterminate', length=(width-4) * 10)

        self.show_button()

        self.grid_columnconfigure(0, weight=1)

    def hide(self):
        self.is_hidden = True
        if self.in_progress:
            self.hide_progress()
        else:
            self.hide_button()

    def show(self):
        self.is_hidden = False
        if self.in_progress:
            self.show_progress()
        else:
            self.show_button()

    def start(self):
        self.hide_button()
        if not self.is_hidden:
            self.show_progress()
        self.progress.config(mode='indeterminate')
        self.progress.start(interval=100)
        self.in_progress = True
        if self.command:
            self.update()
            print("start command")
            self.command()
            print("done command")

    def stop(self):
        self.progress.stop()
        self.progress.config(mode='determinate')
        self.progress.step(999)
        self.in_progress = False

    def reset(self):
        self.stop()
        self.hide_progress()
        if not self.is_hidden:
            self.show_button()

# ----------------------------------------------------


def test_button():
    def do_reset():
        but.reset()

    def do_hide(a, b, c):
        print(f"{a=} {b=} {c=}")
        if hide_var.get():
            but.hide()
        else:
            but.show()

    def do_running(a, b, c):
        print(f"{a=} {b=} {c=}")
        if running_var.get():
            but.start()
        else:
            but.stop()

    def button_click():
        pass

    root = tk.Tk()
    but = ProgressButton(root, text='test', width=8, command=button_click)

    hide_var = tk.BooleanVar(root, False)
    running_var = tk.BooleanVar(root, False)

    hide_check = tk.Checkbutton(root, text='hide', variable=hide_var)
    running_check = tk.Checkbutton(root, text='run', variable=running_var)
    reset_button = tk.Button(root, text='RESET', command=do_reset)
    but.grid(row=0, column=0, sticky=tk.EW)
    hide_check.grid()
    running_check.grid()
    reset_button.grid()

    root.grid_columnconfigure(0, weight=1)

    hide_var.trace_add('write', do_hide)
    running_var.trace_add('write', do_running)

    tk.mainloop()


if __name__ == '__main__':
    test_button()

# End File: progress_button.py
