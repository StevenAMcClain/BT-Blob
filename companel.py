# File: companel.py  -- Communications panel for one device
__author__ = "Steven A. McClain"
__version__ = "0.1.0"


# import os
# import sys
import time
import threading

import tkinter as tk
from tkinter import ttk
from tkinter import filedialog

# import config as cfg

from widgets.autoscroll import ScrolledTreeView

from comport import ComPort
from monitor import Monitor

# from triggers import Triggers

# from blobcomp.buildblob import get_blob_file
from blobcomp.blobfiles import BLOB_BASE_DIRECTORY, binb_filename
# from blobcomp.compiler import Compiler
from blobcomp.unpack import Unpacker, process_blob_rxbuff

from widgets.brightness_widget import BrightnessWidget
from widgets.flags_widget import FlagWidget


BUTTON_WIDTH = 7


def get_blob_file(blob_name: str):
    with (open(binb_filename(blob_name), 'rb') as file):
        return file.read()


class SendWidget(tk.Frame):
    """ controls for one device on com port """

    def __init__(self, parent, config, comport, *args, **kwargs):
        super().__init__(parent, *args, relief=tk.SUNKEN, bd=2, **kwargs)

        self.comport = comport
    # vars
        f = config.get('blob_name', 'blob')
        self.blob_name_var = tk.StringVar(value=f)
        self.force_compile_var = tk.BooleanVar(value=True)
    # widgets
        self.filename_label = tk.Label(self, text="Name: ", justify=tk.LEFT)
        self.filename_entry = tk.Entry(self, textvariable=self.blob_name_var)
        self.filename_button = tk.Button(self, text='...', command=self.select_blob_name_button_event)
        self.send_blob_button = ttk.Button(self, text='SEND BLOB',
                                           command=self.send_blob_file_event,
                                           width=BUTTON_WIDTH * 2)
        self.force_compile_check = tk.Checkbutton(self, text='force\ncompile', variable=self.force_compile_var)
    # layout
        row = 0
        self.filename_label.grid(row=row, column=0)
        self.filename_entry.grid(row=row, column=1, sticky=tk.EW)
        self.filename_button.grid(row=row, column=2)
        row = row + 1
        self.send_blob_button.grid(row=row, column=0, columnspan=2, sticky=tk.W)
        self.force_compile_check.grid(row=row, column=1, sticky=tk.SE)

        self.grid_columnconfigure(1, weight=1)

    def select_blob_name_button_event(self):
        print("Select")
        newname = filedialog.askopenfilename(initialdir=BLOB_BASE_DIRECTORY, title="Select a Blob File",
                                             filetypes=(("Blob files", "*.blob"), ("all files", "*.*")))
        self.blob_name_var.set(newname)

    def send_blob_file_event(self):
        blob_name = self.blob_name_var.get()
        blob = get_blob_file(blob_name)
        if blob:
            print(f"sending blob '{blob_name} {len(blob)=},\n\t[{blob[:20]}].\n\t[{blob[-20:]}].")
            self.comport.send(blob)
            self.event_generate("<<update_info>>")
        else:
            print("read_blob_file_button: no blob!")


class ComPanel(tk.Frame):
    """ controls for one device on com port """

    def __init__(self, parent, config, device_name, mac, port_name, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)

        self.device_name = device_name
        self.port_name = port_name
        self.comport = ComPort(config, self.port_name)

        f = config.get('blob_name', 'blob')
        self.blob_name_var = tk.StringVar(value=f)

        # create widgets
        style = ttk.Style()
        style.theme_use('default')

        self.panes = ttk.PanedWindow(self, orient=tk.VERTICAL)

        self.top_frame = tk.Frame(self.panes)
        self.bottom_tabs = ttk.Notebook(self.panes)

        self.monitor_tab = tk.Frame(self.bottom_tabs)
        self.decompiler_tab = tk.Frame(self.bottom_tabs)

        self.monitor = Monitor(self.monitor_tab, config, port_name, self.comport)
        self.unpacker = Unpacker(self.decompiler_tab)

        # ---------------------------------------------------------------------
        top = self.top_frame
        self.info_frame = tk.Frame(top, relief=tk.SUNKEN, bd=2)

        info_str = f"Port: {port_name}  Device: {device_name}\nMAC: {mac}\n"
        self.info_label_top = tk.Label(self.info_frame, text=info_str, justify=tk.LEFT)

        self.info_label_bottom = tk.Label(self.info_frame, text=f"\n\n\n", justify=tk.LEFT)

        self.getb_button = ttk.Button(self.info_frame, text='GET BLOB',
                                      command=self.get_blob_button_event, width=BUTTON_WIDTH * 2)

        self.info_label_top.grid(row=0, column=0, sticky=tk.NW)
        self.info_label_bottom.grid(row=1, column=0, sticky=tk.NW)
        self.getb_button.grid(row=1, column=1, sticky=tk.SE)
        self.info_frame.grid_columnconfigure(0, weight=1)

        self.send_widget = SendWidget(top, config, self.comport)

        self.sphy_flags = FlagWidget(top, "SPHY: ")
        self.sphy_flags.set_flags_enabled(0x7)

        self.debug_flags = FlagWidget(top, "Debug:")

        ib = config.get('brightness', 1.0)
        self.brightness_widget = BrightnessWidget(top, ib)

        self.scene_list = ScrolledTreeView(top, columns=('1'), show='headings', selectmode=tk.BROWSE)
        self.scene_list.heading('1', text='SCENES')

        self.trigger_list = ScrolledTreeView(top, columns=('1'), show='headings', selectmode=tk.BROWSE)
        self.trigger_list.heading('1', text='TRIGGERS')

    # Layout
        self.panes.pack(fill=tk.BOTH, expand=True)
        self.bottom_tabs.pack(fill=tk.BOTH, expand=True)

        self.monitor.pack(fill=tk.BOTH, expand=True)
        self.unpacker.pack(fill=tk.BOTH, expand=True)

        self.panes.add(self.top_frame)
        self.panes.add(self.bottom_tabs)

        self.bottom_tabs.add(self.monitor_tab, text='Monitor')
        self.bottom_tabs.add(self.decompiler_tab, text='Decompiler')

        row = 0
        self.info_frame.grid(row=row, column=0, rowspan=3, sticky=tk.EW)
        self.send_widget.grid(row=row, column=1, sticky=tk.EW)
        row = row + 1
        self.sphy_flags.grid(row=row, column=1)    # , columnspan=3, sticky=tk.EW)
        row = row + 1
        self.debug_flags.grid(row=row, column=1)
        row = row + 1
        self.brightness_widget.grid(row=row, column=0, columnspan=3, sticky=tk.EW)
        row = row + 1
        self.scene_list.grid(row=row, column=0)
        self.trigger_list.grid(row=row, column=1)

    # add event handlers.
        self.brightness_widget.bind("<<Bright>>", self.update_brightness_event)

        self.sphy_flags.bind('<<Flags>>', self.sphy_flags_event)
        self.debug_flags.bind('<<Flags>>', self.debug_flags_event)

        self.set_no_blob_state()

        self.scene_list.bind("<Button-1>", self.scene_list_click)
        self.scene_list.bind("<Double-Button-1>", self.scene_list_doubleclick)

        self.trigger_list.bind("<Button-1>", self.trigger_list_click)
        self.trigger_list.bind("<Double-Button-1>", self.trigger_list_doubleclick)

        self.send_widget.bind("<<update_info>>", self.start_update_info)
        # send updates.
        self.update_brightness_event()

        self.update_idletasks()
        self.start_update_info()

    # --------------------------------------------------------------------
    def start_update_info(self, *_):
        threading.Timer(1, self.update_info).start()

    def scene_list_click(self, e):
        sel = self.scene_list.selection()
        self.scene_list.selection_clear(selection=sel)

    def scene_list_doubleclick(self, e):
        item = self.scene_list.selection()
        idx = self.scene_list.index(item) + 1
        msg = f"SHOW{idx}".encode('utf-8')
        self.comport.send(msg)

    def trigger_list_click(self, e):
        self.trigger_list.selection_set('')

    def trigger_list_doubleclick(self, e):

        item = self.trigger_list.selection()
        idx = self.trigger_list.index(item) + 1
        msg = f"TRIG{idx}".encode('utf-8')
        self.comport.send(msg)

    def add_scene(self, name, id):
        self.scene_list.insert('', tk.END, values=(id, name))

    def clear_scenes(self):
        tv = self.scene_list
        for row in tv.get_children():
            tv.delete(row)

    def update_info(self):
        info_str, phys, has_blob = self.get_info_string()
        self.info_label_bottom.config(text=info_str)
        print(f"update_info: {info_str}")
        if has_blob:
            threading.Timer(0.1, self.get_blob_button_event).start()
            self.set_with_blob_state()
        else:
            self.set_no_blob_state()
        print(f"PHYS: phys")

    def get_blob_button_event(self):
        self.monitor.start_grab()
        self.unpacker.clear_all_tabs()
        self.unpacker.hide_tabs()
        self.comport.send(b'GETB')
        buff = self.monitor.end_grab()

        if buff:
            if buff != b'<<NONE>>':
                # print(f"do_getb: buff = {buff}")
                upctx, scene_names, trigger_names = process_blob_rxbuff(buff, self.unpacker)
                self.set_with_blob_state()

                tv = self.trigger_list
                for row in tv.get_children():
                    tv.delete(row)

                for name in trigger_names:
                    tv.insert('', tk.END, values=[name])

                tv = self.scene_list
                for row in tv.get_children():
                    tv.delete(row)

                for name in scene_names:
                    tv.insert('', tk.END, values=[name])

                print(f"UPCTX= {upctx}")
        else:
            print("getb fail.")

    def set_no_blob_state(self):
        self.bottom_tabs.hide(self.decompiler_tab)

    def set_with_blob_state(self):
        self.bottom_tabs.add(self.decompiler_tab)
        self.bottom_tabs.select(1)

    def get_device_dump(self, dump):
        self.monitor.start_grab()
        self.comport.send(dump.encode('utf-8'))
        buff = self.monitor.end_grab()
        if buff:
            return buff[0].decode('utf-8')[:-1]
        return buff

    def get_device_version(self):
        return self.get_device_dump('DUMP1')

    def get_device_uuid(self):
        return self.get_device_dump('DUMP2')

    def get_blob_name_and_checksum(self):
        return self.get_device_dump('DUMP4')

    def get_phy_list(self):
        return self.get_device_dump('DUMP3')

    def get_info_string(self):
        istr = self.get_device_dump('DUMP100')
        print(f"istr[{type(istr)}] = {istr}")
        sstr = istr.split('\n')
        return f"{sstr[0]}\n{sstr[1]}\n{sstr[2]}\n", sstr[3], sstr[2][:4] == 'Blob'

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

    def update_brightness_event(self, *_):   # var, ?, 'write'
        b = self.brightness_widget.get_brightness()
        # b = self.get_brightness()
        # self.bright_value.config(text=f"{b:4.4}")

        buf = "BRIG" + str(int(b*100)) + " "
        self.comport.send(bytes(buf, 'utf-8'))

    # def select_blob_name_button_event(self):
    #     print("Select")
    #     newname = filedialog.askopenfilename(initialdir=BLOB_BASE_DIRECTORY, title="Select a Blob File",
    #                                          filetypes=(("Blob files", "*.blob"), ("all files", "*.*")))
    #     self.blob_name_var.set(newname)


__all__ = [ComPanel]

# end file: companel.py


# cfg_name = sys.argv[1] if len(sys.argv) >= 2 else 'BTBlob'
#
# self.config = config = cfg.Config(cfg_name)  # Read configuration
#
# # self.overrideredirect(1)      # Frameless window.
# geometry = config.get('root_geometry', '208x378+0+0')
# self.geometry(geometry)
# # self.minsize(width=180, height=320)
# # self.maxsize(width=180, height=320)
# # self.resizable(False, False)
# self.iconbitmap('BlobEd.ico')
# # self.config(att            toolwindow=True)
# self.blob = None
#
# if os.name == 'posix':
#     self.port_name = "/dev/rfcomm2"
# else:
#     self.port_name = "COM3"   # "COM13"
#
#
# if not self.comport.is_open:
#     exit(1)
#
# self.compiler = Compiler(config)
#
# setup variables.
#     f = config.get('com_enabled', True)
#     self.com_enabled_var = tk.BooleanVar(value=f)
#
#     f = config.get('compiler_opened', False)
#     self.compiler_opened_var = tk.BooleanVar(value=f)

#     self.com_enabled_check = tk.Checkbutton(text="comm", variable=self.com_enabled_var)


# self.blac_button = ttk.Button(self, text='BLAC', command=lambda: self.comport.send(b'BLAC'), width=BUTTON_WIDTH)
# self.compiler_check = tk.Checkbutton(text="compiler", variable=self.compiler_opened_var)
# self.getb_button = ttk.Button(self, text='GET BLOB', command=self.do_getb, width=BUTTON_WIDTH)

# self.send_blob_button = ttk.Button(self, text='SEND BLOB',
#                                    command=self.read_blob_file_button_event,
#                                    width=BUTTON_WIDTH * 2)

# self.triggers = Triggers(self, self.comport)


# self.com_enabled_check.grid(row=row, column=0, columnspan=2, sticky=tk.W)
# row = row + 1
# self.compiler_check.grid(row=row, column=0, columnspan=1, sticky=tk.W)
# self.send_blob_button.grid(row=row, column=1, columnspan=1, sticky=tk.W)
# self.getb_button.grid(row=row, column=2, sticky=tk.W)
# row = row + 1
# self.blac_button.grid(row=row, column=0, sticky=tk.W)
# row = row + 1
# self.triggers.grid(row=row, column=0, columnspan=6, sticky=tk.W)
# row = row + 1
#     self.com_enabled_var.trace_add('write', self.com_enabled_trace)

# self.brightness_var.trace_add("write", self.update_brightness_event)
# self.compiler_opened_var.trace_add('write', self.compiler_opened_trace)

# self.protocol('WM_DELETE_WINDOW', self.on_closing_event)
# self.comport.console.window.protocol('WM_DELETE_WINDOW', self.on_closing_event)

# self.unpacker_window = UnpackWindow(config)
# self.unpacker = self.unpacker_window.unpacker

# self.unpack_window = win = tk.Toplevel()
# geometry = config.get('bview_geometry', '208x378+0+0')
# self.unpack_window.geometry(geometry)
# win.withdraw()     # hide window
# win.title("Blob Viewer")
# win.protocol("WM_DELETE_WINDOW", self.on_closing_unpack_window)
#
# self.unpacker = Unpacker(self.unpack_window)
# self.unpacker.pack(fill=tk.BOTH, expand=True)
# def compiler_opened_trace(self, *_):
#     # print("compiler opened")
#     if self.compiler_opened_var.get():
#         print("Open")
#         self.compiler.show()
#         # self.unpacker_window.show()
#     else:
#         print("Close")
#         self.compiler.hide()
#         # self.unpacker_window.hide()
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

# def com_enabled_trace(self, *_):
#     ce = self.com_enabled_var.get()
#     print(f"Traced variable {ce}")
#     if ce:
#         try:
#             self.comport.port.open()
#         except:  # SerialException:
#             print("SerialException")
#             try:
#                 self.comport.port.open()
#             except:  # SerialException:
#                 self.com_enabled_var.set(False)
#     else:
#         self.comport.port.close()
# def read_blob_file_button_event(self):
#     blob_name = self.blob_name_var.get()
#     blob = get_blob_file(blob_name)
#     if blob:
#         print(f"sending blob '{blob_name} {len(blob)=},\n\t[{blob[:20]}].\n\t[{blob[-20:]}].")
#         self.comport.send(blob)
#     else:
#         print("read_blob_file_button: no blob!")
#
# def on_closing_event(self):
#     def save_geometry(name, item):
#         geometry = item.geometry()
#         print(f"save_geometry[{name}]: {geometry}")
#         config.set(f'{name}_geometry', geometry)
#
#     def save_comport():
#         save_geometry('comport', self.comport.monitor.window)
#         val = self.comport.get_config_str()
#         config.set('comport', val)
#
#     print("BTBlob: on_closing")
#
#     config = self.config
#
#     self.brightness_widget.save_config(config)
#
#     config.set('blob_name', self.blob_name_var.get())
#     # config.set('brightness', self.brightness_var.get())
#     config.set('com_enabled', self.com_enabled_var.get())
#     config.set('compiler_opened', self.compiler_opened_var.get())
#
#     save_geometry('root', self)
#     save_geometry('unpacker_window', self.unpacker_window.window)
#
#     self.compiler.save_config(config)
#
#     save_comport()
#
#     config.save()  # Save configuration
#     self.compiler.destroy()
#     self.comport.__del__()
#     self.destroy()

#
# def run():
#     app = App()
#     app.mainloop()
#
#
# if __name__ == '__main__':
#     run()

