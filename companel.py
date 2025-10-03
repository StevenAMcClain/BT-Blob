# File: companel.py  -- Communications panel for one device
__author__ = "Steven A. McClain"
__version__ = "0.1.0"

import threading
import time

import tkinter as tk
from tkinter import ttk

import config as cfg

from blobcomp.unpack import Unpacker, process_blob_rxbuff

from comsoc import ComSoc
from monitor import Monitor

from widgets.autoscroll import ScrolledTreeView
from widgets.brightness_widget import BrightnessWidget
from widgets.flags_widget import FlagWidget
from widgets.progress_button import ProgressButton
from widgets.send_widget import SendWidget

BUTTON_WIDTH = 14

SASHPOS_NOT_CONNECTED = 33
SASHPOS_NO_BLOB = 136
SASHPOS_WITH_BLOB = 410


class ComPanel(tk.Frame):
    """ controls for one device on com port """

    def __init__(self, parent, base, config: cfg.Config, device_name, port_name, *args, **kwargs):
        super().__init__(parent, *args, bd=8, relief=tk.GROOVE, **kwargs)

        self.is_connected = True           # True if currently connected to device.
        # self.has_blob = True               # True if blob has been read and unpacked.
        self.has_blob = False               # True if blob has been read and unpacked.

        self.device_name = device_name
        self.port_name = port_name

        self.base = base
        self.config = config

        # self.comport = ComPort(config, self.port_name)
        self.comport = ComSoc(config, self.port_name)

    # create widgets
        style = ttk.Style()
        style.theme_use('default')

        self.panes = ttk.PanedWindow(self, orient=tk.VERTICAL)

        self.top_frame = tk.Frame(self.panes)
        self.bottom_tabs = ttk.Notebook(self.panes)

        self.monitor_tab = tk.Frame(self.bottom_tabs)
        self.decompiler_tab = tk.Frame(self.bottom_tabs)

        self.monitor = Monitor(self.monitor_tab, config, port_name, self.comport)
        x = config.get(base + '_mon_string', '')
        self.monitor.send_string_var.set(x)

        self.unpacker = Unpacker(self.decompiler_tab)

        # ---------------------------------------------------------------------
        top = self.top_frame

        self.device_info_frame = tk.Frame(top, relief=tk.SUNKEN, bd=2)
        self.connect_button = ProgressButton(self.device_info_frame, '  CONNECT  ', BUTTON_WIDTH,
                                             self.connect_button_event)
        info_str = f"{device_name} [{port_name}]  "
        self.device_info_label = tk.Label(self.device_info_frame, text=info_str, anchor="w")

        self.connect_button.start()
        self.error_info_text = tk.Text(self.device_info_frame, wrap=tk.WORD, height=4, width=60)

        self.connect_info_frame = tk.Frame(top, relief=tk.SUNKEN, bd=2)
        self.connect_info_label = tk.Label(self.connect_info_frame, text=f"\n\n\n", anchor="w")

        self.get_blob_button = ttk.Button(self.connect_info_frame, text='  GET BLOB ',
                                          command=self.get_blob_button_event, width=BUTTON_WIDTH)

        self.send_widget = SendWidget(top, base, config, self.comport, self.unpacker)

        self.debug_flags = FlagWidget(top, "Debug:", 16)
        self.sphy_flags = FlagWidget(top, "SPHY: ", 8)
        self.emask_flags = FlagWidget(top, "EMASK: ", 8)

        self.brightness_widget = BrightnessWidget(top, 0.0)

        self.scene_list = ScrolledTreeView(top, columns='1', show='headings', selectmode=tk.BROWSE)
        self.scene_list.heading('1', text='SCENES')

        self.trigger_list = ScrolledTreeView(top, columns='1', show='headings', selectmode=tk.BROWSE)
        self.trigger_list.heading('1', text='TRIGGERS')

    # Layout
        self.connect_button.grid(row=0, column=0, sticky=tk.NW)
        self.device_info_label.grid(row=0, column=1, sticky=tk.EW)

        self.connect_info_label.grid(row=0, column=1, sticky=tk.EW)

        self.device_info_frame.grid_columnconfigure(1, weight=1)
        self.connect_info_frame.grid_columnconfigure(1, weight=1)

        top.columnconfigure(0, weight=1)

        self.panes.pack(fill=tk.BOTH, expand=True)
        self.bottom_tabs.pack(fill=tk.BOTH, expand=True)

        self.monitor.pack(fill=tk.BOTH, expand=True)
        self.unpacker.pack(fill=tk.BOTH, expand=True)

        self.bottom_tabs.add(self.monitor_tab, text='Monitor')
        self.bottom_tabs.add(self.decompiler_tab, text='Decompiler')

        self.panes.add(self.top_frame)
        self.panes.add(self.bottom_tabs)

        # self.old_sashpos = config.get(base + '_sash_pos', 500)
        # self.panes.sashpos(0, self.old_sashpos)

        row = 0
        self.device_info_frame.grid(row=row, column=0, columnspan=3, sticky=tk.EW)

    # add event handlers.
        self.brightness_widget.bind("<<Bright>>", self.update_brightness_event)

        self.sphy_flags.bind('<<Flags>>', self.sphy_flags_event)
        self.emask_flags.bind('<<Flags>>', self.emask_flags_event)
        self.debug_flags.bind('<<Flags>>', self.debug_flags_event)

        self.scene_list.bind("<Button-1>", self.scene_list_click)
        self.scene_list.bind("<Double-Button-1>", self.scene_list_doubleclick)

        self.trigger_list.bind("<Button-1>", self.trigger_list_click)
        self.trigger_list.bind("<Double-Button-1>", self.trigger_list_doubleclick)

        self.send_widget.bind("<<update_info>>", self.start_update_info)

        top = self.winfo_toplevel()
        top.bind('<<opened>>', self.port_opened_event)
        top.bind('<<closed>>', self.port_closed_event)
        top.bind('<<try_failed>>', self.port_failed_event)

    # final setup.
        self.panes.update_idletasks()
        self.update_idletasks()
        self.has_blob = True               # True if blob has been read and unpacked.
        self.set_no_blob_state()

        self.is_connected = True           # True if currently connected to device.
        self.set_not_connected_state()

        # sp = config.get(base + '_sash_pos', 100)
        # self.panes.sashpos(0, sp)

    # --------------------------------------------------------------------
    def connect_button_event(self):
        if self.is_connected:
            self.comport.close()
        else:
            self.error_info_text.delete('1.0', tk.END)
            self.error_info_text.grid_forget()
            self.update()
            self.comport.try_open()

    def set_no_blob_state(self):
        if self.has_blob:
            self.sphy_flags.grid_forget()
            self.emask_flags.grid_forget()
            self.brightness_widget.grid_forget()
            self.scene_list.grid_forget()
            self.trigger_list.grid_forget()
            self.get_blob_button.grid_forget()
            print("+++++++++++  HIDE BOTTOM")
            self.bottom_tabs.hide(1)
            self.panes.sashpos(0, SASHPOS_NO_BLOB)
            self.has_blob = False                       # No Blob now.

    def set_with_blob_state(self):
        if not self.has_blob:
            row = 10
            self.scene_list.grid(row=row, column=0, sticky=tk.W)
            self.trigger_list.grid(row=row, column=1, sticky=tk.W)
            print("+++++++++++  ADDED BOTTOM")
            self.bottom_tabs.add(self.decompiler_tab, text='Decompiler')
            self.bottom_tabs.select(1)

            row = 5
            self.sphy_flags.grid(row=row, column=0, columnspan=3, sticky=tk.EW)
            row += 1
            self.emask_flags.grid(row=row, column=0, columnspan=3, sticky=tk.EW)
            row += 1
            self.brightness_widget.grid(row=row, column=0, columnspan=3, sticky=tk.EW)
            self.panes.sashpos(0, SASHPOS_WITH_BLOB)
            self.has_blob = True                        # Has blob now.

    def set_not_connected_state(self):
        if self.is_connected:
            self.connect_button.set_text('  CONNECT  ')
            self.set_no_blob_state()
            # self.brightness_widget.grid_forget()
            # self.sphy_flags.grid_forget()
            self.debug_flags.grid_forget()
            self.connect_info_frame.grid_forget()
            self.send_widget.grid_forget()
            self.bottom_tabs.hide(self.monitor_tab)
            # self.old_sashpos = self.panes.sashpos(0)
            self.panes.remove(self.bottom_tabs)
            self.get_blob_button.grid_forget()
            self.error_info_text.delete('1.0', tk.END)
            # self.error_info_text.grid(row=1, column=0, columnspan=2, sticky=tk.NW)
            self.debug_flags.enable(False)
            # self.panes.sashpos(0, SASHPOS_NOT_CONNECTED)
            self.is_connected = False               # Not connected now.

    def set_connected_state(self):
        if not self.is_connected:
            self.error_info_text.grid_forget()
            self.get_blob_button.grid(row=0, column=0, sticky=tk.NW)
            self.connect_button.set_text('DISCONNECT ')
            self.panes.add(self.bottom_tabs)
            self.bottom_tabs.add(self.monitor_tab, text='Monitor')
            self.bottom_tabs.select(1)
            row = 2
            self.connect_info_frame.grid(row=row, column=0, columnspan=3, sticky=tk.EW)
            row += 1
            self.debug_flags.grid(row=row, column=0, columnspan=3, sticky=tk.EW)
            row += 1
            self.send_widget.grid(row=row, column=0, columnspan=3, sticky=tk.EW)
            self.debug_flags.enable(True)
            self.is_connected = True               # Is connected now.

    def port_opened_event(self, e):
        print(f"port_opened_event: {e=}")
        self.connect_button.reset()
        self.set_connected_state()
        # self.update_brightness_event()
        self.start_update_info()

    def port_closed_event(self, e):
        print(f"port_closed_event: {e=}")
        self.connect_button.reset()
        self.set_not_connected_state()

    def port_failed_event(self, e):
        print(f"port_failed_event: {e=}")
        self.connect_button.reset()
        self.error_info_text.insert(tk.END, self.comport.last_error)
        self.error_info_text.grid(row=1, column=0, columnspan=2, sticky=tk.NW)

    def scene_list_click(self, _):
        sel = self.scene_list.selection()
        self.scene_list.selection_clear(selection=sel)

    def scene_list_doubleclick(self, _):
        item = self.scene_list.selection()
        idx = self.scene_list.index(item[0]) + 1
        msg = f"SHOW{idx}".encode('utf-8')
        self.comport.send(msg)

    def trigger_list_click(self, _):
        self.trigger_list.selection_set('')

    def trigger_list_doubleclick(self, _):
        item = self.trigger_list.selection()
        idx = self.trigger_list.index(item[0]) + 1
        msg = f"TRIG{idx}".encode('utf-8')
        self.comport.send(msg)

    def add_scene(self, name, scene_id):
        self.scene_list.insert('', tk.END, values=(scene_id, name))

    def clear_scenes(self):
        tv = self.scene_list
        for row in tv.get_children():
            tv.delete(row)

    def get_blob_button_event(self):
        if self.get_blob_button['text'] in ['GET INFO', '        ']:
            self.start_update_info()
        else:
            self.unpacker.clear_all_tabs()
            self.unpacker.hide_tabs()

            time.sleep(0.05)                                 # Delay for a bit.
            self.monitor.start_grab()
            time.sleep(0.05)                                 # Delay for a bit.
            self.monitor.end_grab()

            self.monitor.start_grab()
            self.comport.send(b'XBLB')
            time.sleep(0.05)                                 # Delay for a bit.
            buff = self.monitor.end_grab()

            if buff:
                if buff != b'<<NONE>>':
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

    def grab_comport_buff(self, dump: str):
        self.monitor.start_grab()
        self.comport.send(dump.encode('utf-8'))
        buff = self.monitor.end_grab()
        if buff:
            return buff.decode('utf-8')[:-1]
        return buff

    def get_info_strings(self):        # -> info_str, phys, has_blob, phy_masks, debug_mask
        self.connect_info_label['text'] = "...Updating..."
        istr = self.grab_comport_buff('DUMP100')
        if istr:
            print(f"istr[{type(istr)}] = {istr}")
            sstr = istr.split('\n')
            if len(sstr) >= 6:
                return f"{sstr[0]} {sstr[1]}  {sstr[2]}", sstr[3], sstr[2][:4] == 'Blob', sstr[4], sstr[5]
            else:
                return "Bad Info", "Bad Info", False, "PhyMask: 0x0, 0x0", "Debug: 0x0"
        else:
            return "NO INFO", "NO INFO", False, "PhyMask: 0x0, 0x0", "Debug: 0x0"

    def update_info(self):
        info_str, phys, has_blob, phy_masks, debug_mask = self.get_info_strings()

        self.connect_info_label['text'] = info_str

        if info_str == "NO INFO":
            self.get_blob_button['text'] = 'GET INFO'
            do_enable = False
        elif has_blob:
            self.get_blob_button['text'] = 'GET BLOB'
            do_enable = True
        else:
            self.get_blob_button['text'] = '        '
            do_enable = True

        self.sphy_flags.enable(do_enable)
        self.emask_flags.enable(do_enable)
        self.brightness_widget.enable(do_enable)

        print(f"update_info: {info_str}")

        if has_blob:
            threading.Timer(0.1, self.get_blob_button_event).start()
            self.set_with_blob_state()
        else:
            self.set_no_blob_state()

        if phy_masks[:9] == 'PhyMask: ':
            s = phy_masks[9:].split(', ')
            self.sphy_flags.set_flags_enabled(int(s[0], 16))
            self.sphy_flags.set_flags_value(int(s[1], 16))
            print(f"phy_masks: {s[0]} {s[1]}")

        if debug_mask[:7] == 'Debug: ':
            dbg_mask = int(debug_mask[7:], 16)
            self.debug_flags.set_flags_value(dbg_mask)

    def start_update_info(self, *_):
        threading.Timer(0.5, self.update_info).start()
        # threading.Timer(1, self.update_info).start()

    def sphy_flags_event(self, _):
        if self.has_blob:
            b = self.sphy_flags.get_flags_value()
            buf = "SPHY" + str(b) + " "
            self.comport.send(bytes(buf, 'utf-8'))
            print(f"SPHY FLAGS CHANGE: {b}")

    def debug_flags_event(self, _):
        b = self.debug_flags.get_flags_value()
        buf = "SETQ DEBUG " + str(b) + " "
        self.comport.send(bytes(buf, 'utf-8'))
        print(f"DEBUG FLAGS CHANGE {b}")

    def emask_flags_event(self, _):
        if self.has_blob:
            b = self.emask_flags.get_flags_value()
            buf = "SETQ EMASK " + str(b) + " "
            self.comport.send(bytes(buf, 'utf-8'))
            print(f"EMASK CHANGE: {b}")

    def update_brightness_event(self, *_):   # var, ?, 'write'
        b = self.brightness_widget.get_brightness()
        # buf = "BRIG" + str(b) + " "
        buf = "SETQ BRIGHT " + str(b) + " "
        self.comport.send(bytes(buf, 'utf-8'))

    def save_config(self):
        base = self.base
        config = self.config
        config.set(base + '_blob_name', self.send_widget.blob_name_var.get())
        config.set(base + '_force_compile', self.send_widget.force_compile_var.get())
        config.set(base + '_mon_string', self.monitor.send_string_var.get())
        # config.set(base + '_sash_pos', self.old_sashpos)

    # def select_blob_name_button_event(self):
    #     print("Select")
    #     newname = filedialog.askopenfilename(initialdir=BLOB_BASE_DIRECTORY, title="Select a Blob File",
    #                                          filetypes=(("Blob files", "*.blob"), ("all files", "*.*")))
    #     self.blob_name_var.set(newname)


__all__ = [ComPanel]

# end file: companel.py
