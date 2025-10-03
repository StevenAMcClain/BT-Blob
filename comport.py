""" File: comport.py --- handles updating LEDs """

import serial
# import serial.tools.list_ports as lp

from comdevice import ComDevice


class ComPort(ComDevice):

    def try_open(self):
        print(f"Opening comm port '{self.port_name}'")
        try:
            self.serial_port = serial.Serial(self.port_name, baudrate=115200)
        except Exception as e:
            self.last_error = f"can't open {self.port_name} {e}"
            print(f"*** ComPort error : {self.last_error}")
        else:
            print("open comm else.")

    def close(self):
        self.serial_port = None

    def __init__(self, config, port_name):
        self.serial_port = None
        self.port_name = port_name
        self.try_open()
        self.last_error = ''

    def send(self, data: bytes):
        if self.serial_port:
            self.serial_port.write(data)
            self.serial_port.flushOutput()

    def recv(self):
        port = self.serial_port
        try:
            bytes_ready = port.in_waiting
            if bytes_ready:
                buff = port.read(size=bytes_ready)
                return buff
        except Exception as e:
            print(f"comport.get: EXCEPTION {e}")
            self.close()
        finally:
            pass

    def get_config_str(self) -> str:
        return self.port_name + str(self.serial_port.get_settings())

# EndFile: comport.py

# from monitor import open_monitor_window
# MAX_LINES = 100

# def get_port_list():
#     port_list = []
#     for cp in lp.comports():
#         port_list.append(f"{cp.name}")
#     return port_list

