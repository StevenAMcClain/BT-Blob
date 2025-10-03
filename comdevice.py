
from abc import ABC, abstractmethod


class ComDevice(ABC):

    @abstractmethod
    def try_open(self):
        pass  # This is an abstract method, no implementation here.

    @abstractmethod
    def close(self):
        pass  # This is an abstract method, no implementation here.

    @abstractmethod
    def send(self, data: bytes):
        pass  # This is an abstract method, no implementation here.

    @abstractmethod
    def recv(self):
        pass  # This is an abstract method, no implementation here.

    @abstractmethod
    def get_config_str(self) -> str:
        pass  # This is an abstract method, no implementation here.


# EndFile: comport.py

# from monitor import open_monitor_window
# MAX_LINES = 100

# def get_port_list():
#     port_list = []
#     for cp in lp.comports():
#         port_list.append(f"{cp.name}")
#     return port_list

