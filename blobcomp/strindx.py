# File: StrindX.h -- Functions to create string tables.

from blobcomp.parserutils import pack_four


def unpack_strindx_string(strdx, idx):
    if idx and idx <= len(strdx):
        idx = idx - 1
        res = []
        while strdx[idx] > 0:
            res.extend([chr(strdx[idx])])
            idx = idx + 1
        return ''.join(res)
    else:
        return "<badstrdx>"


class StrindX:
    stringstable = b""

    def add(self, string: str) -> int:
        rval = len(self.stringstable)
        newstr = bytes(string, 'utf-8') + b"\0"
        padsize = len(newstr) % 4
        if padsize:
            newstr = newstr + bytes(4 - padsize)
        self.stringstable = self.stringstable + newstr
        return 1 + rval

    def pack(self):
        stab = self.stringstable
        xx = []
        i = 0
        for _ in range(int(len(stab) / 4)):
            st = pack_four(stab[i], stab[i + 1], stab[i + 2], stab[i + 3])
            i = i + 4
            xx.extend([st])
        # print(f"StrindX Pack: {xx=}")
        return xx

    def unpack(self, idx):
        return unpack_strindx_string(self.stringstable, idx)


# End: StrindX.h
