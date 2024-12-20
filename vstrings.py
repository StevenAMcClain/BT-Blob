# File: vstrings.py   -- handle virtual led strings.  (maps onto physical strings).

class VString:
    index = {}
    array = []

    def add(self, name, vstr):
        self.index[name] = vstr

    def pack_index(self):
        return [1, 2, 3]

    def pack_array(self):
        return [4, 5, 6]


# endfile: vstring.py
