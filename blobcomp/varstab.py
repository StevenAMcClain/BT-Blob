
import struct
from blobcomp.context import Context

VAR_IDX = 0
VAR_TYPE = 1
VAR_VAL = 2

var_type_names = ['uint', 'int', 'long', 'float', 'double']

VAR_TYPE_INT = 0
VAR_TYPE_UINT = 1
VAR_TYPE_LONG = 2
VAR_TYPE_FLOAT = 3
VAR_TYPE_DOUBLE = 4

var_type_mask = ((1 << 28) - 1)
global_flag = (1 << 28)
internal_flag = (1 << 29)

internal_list = {
    'debg': [internal_flag | 0, 1, 0], 'engm': [internal_flag | 1, 1, 0], 'phym': [internal_flag | 2, 1, 0],
    'brig': [internal_flag | 3, 1, 0], 'tik0': [internal_flag | 4, 1, 0], 'tik1': [internal_flag | 5, 1, 0],
    'tik2': [internal_flag | 6, 1, 0], 'tik3': [internal_flag | 7, 1, 0], 'tik4': [internal_flag | 8, 1, 0],
    'tik5': [internal_flag | 9, 1, 0], 'tik6': [internal_flag | 10, 1, 0], 'tik7': [internal_flag | 11, 1, 0]
}

internal_list_idx_map = {
    internal_flag | 0: 'debg', internal_flag | 1: 'engm', internal_flag | 2: 'phym',
    internal_flag | 3: 'brig', internal_flag | 4: 'tik0', internal_flag | 5: 'tik1',
    internal_flag | 6: 'tik2', internal_flag | 7: 'tik3', internal_flag | 8: 'tik4',
    internal_flag | 9: 'tik5', internal_flag | 10: 'tik6', internal_flag | 11: 'tik7',
}


def type_code(var_type):
    return var_type_names.index(var_type)


def float_to_bytes(val: float) -> int:
    packed = struct.pack('f', val)  # 'f' = 32-bit float
    return int(struct.unpack('I', packed)[0])


def bytes_to_float(val: int) -> float:
    packed = struct.pack('I', val)  # 'f' = 32-bit float
    f = float(struct.unpack('f', packed)[0])
    return round(f, 6)


def var_type_to_str(vt):
    vt = vt & 0xFFFF
    if vt < len(var_type_names):
        return var_type_names[vt]
    return '<type?>'


class VarsTab:
    local_idx = 0
    global_idx = global_flag
    internal_idx = internal_flag

    vars = {}

    def add_local(self, name, var_type, val=0):
        self.vars[name] = [self.local_idx, type_code(var_type), val]
        self.local_idx = self.local_idx + 1

    def add_global(self, name, var_type, val=0):
        self.vars[name] = [self.global_idx, type_code(var_type), val]
        self.global_idx = self.global_idx + 1

    def add(self, name, is_local, var_type, val=0):
        if is_local:
            self.add_local(name, var_type, val)
        else:
            self.add_global(name, var_type, val)

    def find(self, name) -> bool:
        return name in internal_list or name in self.vars

    def val(self, name):
        return self.vars[name] if name in self.vars \
            else internal_list[name] if name in internal_list else None

    def idx(self, name) -> int:
        return self.vars[name][VAR_IDX] if name in self.vars \
            else internal_list[name][VAR_IDX] if name in internal_list else 0

    def pack(self, ctx: Context):
        blob = []
        for name in self.vars:
            val = self.vars[name]
            str_idx = ctx.strindx.add(name)
            var_val = val[VAR_VAL]
            init_val = float_to_bytes(var_val) if isinstance(var_val, float) else var_val
            print(f"{type(var_val)=}  {type(init_val)=} {init_val=}")
            blob.extend([str_idx, val[VAR_IDX], val[VAR_TYPE], init_val])
        return blob

    def clear(self):
        self.vars = {}
        self.add_local('acc', 'int')  # always add local accumulator.

    def __init__(self):
        self.clear()


# End File: varstab.py
