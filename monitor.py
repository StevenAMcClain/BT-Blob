""" File: monitor.py --- opens a window to monitor a text stream """

import threading
import time

import tkinter as tk
from tkinter.scrolledtext import ScrolledText

MAX_LINES = 100


class Monitor(tk.Frame):
    def __init__(self, parent, config, name, comport, **kwargs):
        super().__init__(parent, **kwargs)

        self.name = name
        self.comport = comport
        self.comport_name = comport

        self.is_busy = False
        self.is_changed = False

        self.do_write = True
        self.do_save = False
        self.saved = []

        self.lock = threading.Lock()

        self.text = ScrolledText(self, bg="black", fg="white")

        f = config.get('send_string', '')
        self.send_string_var = tk.StringVar(value=f)

        frm = self.send_button_frame = tk.Frame(self)
        self.send_string_label = tk.Label(frm, text="Send: ", justify=tk.LEFT)
        self.send_string_entry = tk.Entry(frm, textvariable=self.send_string_var)
        self.send_string_button = tk.Button(frm, text='->', command=self.send_string_button_event)

        row = 0
        self.send_string_label.grid(row=row, column=0, sticky=tk.W)
        self.send_string_entry.grid(row=row, column=1, sticky=tk.EW)
        self.send_string_button.grid(row=row, column=2, sticky=tk.E)

        frm.grid_columnconfigure(1, weight=1)

        row = 0
        self.text.grid(row=row, column=0, columnspan=3, sticky=tk.NSEW)
        row = row + 1
        frm.grid(row=row, column=0, columnspan=3, sticky=tk.EW)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # win.protocol("WM_DELETE_WINDOW", self.hide)
        self.text.bind("<Button>", self.handle_single_click)
        self.text.bind("<Double-1>", self.handle_double_click)
        self.send_string_entry.bind('<Return>', self.send_string_button_event)

        self.show_input_thread_id = threading.Thread(target=self.show_input_thread, name='show_input')
        self.monitor_running = True
        self.show_input_thread_id.start()

    def send_string_button_event(self, _=None):
        v = self.send_string_var.get()
        print(f"send_string: {v}")
        self.comport.send(bytes(v + ' ', 'utf-8'))

    def __del__(self):
        print("Monitor: __del__")
        if self.show_input_thread_id:
            self.monitor_running = False
            self.show_input_thread_id.join()

    def handle_single_click(self, _):
        self.send_string_entry.focus_set()

    def handle_double_click(self, _):
        self.text.delete(1.0, tk.END)
        self.send_string_entry.focus_set()

    def write(self, msg):
        self.lock.acquire()
        if self.do_save:
            self.saved.append(msg)

        if self.do_write:
            self.text.insert(tk.END, msg)
            self.text.see(tk.END)

            num_lines = len(self.text.get('0.0', 'end').split('\r\n'))

            if num_lines > MAX_LINES:
                self.text.delete('1.0', f'{num_lines - MAX_LINES}.5 linestart')

            self.text.update()
            self.text.update_idletasks()
        self.lock.release()

    def start_save(self):
        self.lock.acquire()
        if not self.do_save:
            self.saved = []
            self.do_save = True
        else:
            print("save already started.")
        self.lock.release()
        self.set_changed()

    def stop_save(self):
        self.lock.acquire()
        self.do_save = False
        self.lock.release()
        self.set_changed()
        return self.saved

    def start_write(self):
        self.lock.acquire()
        self.do_write = True
        self.lock.release()
        self.set_changed()

    def stop_write(self):
        self.lock.acquire()
        self.do_write = False
        self.lock.release()
        self.set_changed()

    def show_input_thread(self):                       # Monitor task.
        print("show_input: starts.")
        last_port_open_val = False
        while self.monitor_running:
            port = self.comport.port

            if not port:
                self.comport.try_open()
                port = self.comport.port

            if port:
                is_open = port.is_open
                if is_open != last_port_open_val:
                    last_port_open_val = is_open
                    event_type = '<<COMPORT OPEN>>' if is_open else '<<COMPORT CLOSED>>'
                    self.event_generate(event_type)
                    print(event_type)
                if is_open:
                    try:
                        bytes_ready = port.in_waiting
                        if bytes_ready:
                            self.is_busy = True
                            # print("IS BUSY")
                            buff = port.read(size=bytes_ready)
                            self.write(buff)
                        else:
                            # print("NOT BUSY")
                            self.is_busy = False
                    except:
                        print("show_input_thread: EXCEPTION")
                        self.comport.close()
                    finally:
                        pass

            self.is_changed = False
            time.sleep(0.1)
        print("show_input: exits.")

    def wait_changed(self):
        while self.is_changed:
            time.sleep(0.1)

    def set_changed(self):
        self.is_changed = True
        self.wait_changed()

    def start_grab(self):
        self.start_save()
        self.stop_write()

    def end_grab(self):
        time.sleep(0.2)
        while self.is_busy:
            print("busy")
            time.sleep(0.2)
        buff = self.stop_save()
        self.start_write()
        return buff

# class MonitorWindow(Monitor):
#     def __init__(self, config, name, comport):
#         win = self.window = tk.Toplevel()
#
#         geometry = config.get(name + '_monitor', '660x400+8+400')
#         win.geometry(geometry)
#
#         win.iconbitmap('BlobEd.ico')
#         super().__init__(win, config, name, comport)
#         self.pack(fill=tk.BOTH, expand=True)
#         self.set_title(True)
#
#     def save_config(self, config):
#         def save_geometry(name, item):
#             geometry = item.geometry()
#             print(f"save_geometry[{name}]: {geometry}")
#             config.set(f'{name}_geometry', geometry)
#
#         save_geometry(self.name + '_monitor', self.window)
#
#     def show(self):
#         self.window.deiconify()    # show window
#
#     def hide(self):
#         self.window.withdraw()     # hide window
#
#     def set_title(self, opened):
#         status = 'Opened' if opened else 'Closed'
#         self.window.title(f"{self.comport_name} - {status}")
#
#
# def open_monitor_window(config, name, comport):
#     monitor = MonitorWindow(config, name, comport)
#     return monitor


# EndFile: monitor.py
