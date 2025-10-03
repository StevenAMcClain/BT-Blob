# File: StrindX.h -- Functions to create string tables.

from blobcomp.parserutils import pack_four


def unpack_strindx_string(str_idx, idx):
    if idx and idx <= len(str_idx):
        idx = idx - 1
        res = []
        while str_idx[idx] > 0:
            res.append(chr(str_idx[idx]))
            idx = idx + 1
        return ''.join(res)
    else:
        return "<badstrdx>"


class StrindX:
    strings_table = b""

    def add(self, string: str) -> int:
        rval = len(self.strings_table)
        new_str = bytes(string, 'utf-8') + b"\0"
        pad_size = len(new_str) % 4
        if pad_size:
            new_str = new_str + bytes(4 - pad_size)
        self.strings_table = self.strings_table + new_str
        return 1 + rval

    def pack(self):
        stab = self.strings_table
        xx = []
        i = 0
        for _ in range(int(len(stab) / 4)):
            st = pack_four(stab[i], stab[i + 1], stab[i + 2], stab[i + 3])
            i = i + 4
            xx.append(st)
        # print(f"StrindX Pack: {xx=}")
        return xx

    def unpack(self, idx):
        return unpack_strindx_string(self.strings_table, idx)


# End: StrindX.h
