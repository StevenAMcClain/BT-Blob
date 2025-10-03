""" File: com_soc.py --- handles socket communications """

import socket
import threading
# import time

from comdevice import ComDevice


class ComSoc(ComDevice):
    def try_open(self):
        if not self.is_opened:
            self.try_failed = False
            print(f"Opening socket '{self.port_address}'")
            try:
                self.last_error = ''
                s = self.socket = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)   # ----
                s.settimeout(9)
                s.connect((self.port_address, 1))
                s.settimeout(0.1)

            except Exception as e:
                # noinspection PyUnresolvedReferences
                if e.errno == 10048:     # or e.errno == 10060:
                    print("e=10048 (port opened)")
                    self.is_opened = True
                else:
                    self.last_error = f"can't open {self.port_address} {e}"
                    print(f"*** ComSock error : {self.last_error}")
                    self.close()
                    self.is_opened = False
                    self.try_failed = True
            else:
                print("port opened.")
                self.is_opened = True

    def close(self):
        print(f"ComSoc: close {self.port_address}")
        if self.socket:
            self.socket.close()
            self.socket = None
        self.is_opened = False

    def __init__(self, config, port_address):
        socket.setdefaulttimeout(10)
        self.socket = None
        self.try_failed = False
        self.is_opened = False
        self.port_address = port_address
        self.last_error = ''
        t = threading.Timer(0.1, self.try_open)
        t.start()

    def send(self, data: bytes):
        if self.socket:
            try:
                self.socket.sendall(data)
            except Exception as e:
                print(f"ComSoc: send exception {e}")
                self.close()

    def recv(self):
        buff = ''
        if self.is_opened:
            port = self.socket
            try:
                buff = port.recv(4096)
            except TimeoutError:
                pass
            except Exception as e:
                print(f"ComSoc: recv exception {e}")
                self.close()
        return buff

    def get_config_str(self) -> str:
        return self.port_address

# EndFile: com_soc.py
