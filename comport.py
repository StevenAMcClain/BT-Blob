""" File: comport.py --- handles updating LEDs """

import serial
# import serial.tools.list_ports as lp

# import threading
# import time


class ComPort:

    def try_open(self):
        print(f"Opening comm port '{self.port_name}'")
        try:
            self.port = serial.Serial(self.port_name, baudrate=115200)
        except Exception as e:
            print(f"*** ComPort error : can't open {self.port_name} {e}")
        else:
            print("open comm else.")

    def close(self):
        self.port = None

    def __init__(self, config, port_name):  # , open_console=False):
        self.port = None
        self.port_name = port_name
        self.try_open()

    def send(self, data: bytes):
        if self.port:
            self.port.write(data)
            self.port.flushOutput()

    def get_config_str(self) -> str:
        return self.port_name + str(self.port.get_settings())

# EndFile: comport.py

# from monitor import open_monitor_window
# MAX_LINES = 100

# def get_port_list():
#     port_list = []
#     for cp in lp.comports():
#         port_list.append(f"{cp.name}")
#     return port_list

