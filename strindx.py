# File: StrindX.h -- Functions to create string tables.

class StrindX:
    stringstable = b""

    def add(self, name: str, string: str) -> int:
        rval = len(self.stringstable)
        self.stringstable = self.stringstable + bytes(string, 'utf-8') + b"\0"

        return rval

    def pack(self):
        xx = []
        for y in self.stringstable:
            xx.extend([y])
        print(f"StrindX Pack: {xx=}")
        return xx


# End: StrindX.h
