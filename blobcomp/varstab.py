
from blobcomp.context import Context


class VarsTab:
    vars = {}

    def add(self, name, val=0):
        self.vars[name] = val

    def find(self, name) -> bool:
        if name in self.vars:
            return True
        else:
            return False

    def idx(self, name) -> int:
        for i, n in enumerate(self.vars):
            if n == name:
                return i + 1

    def val(self, name) -> bool:
        if name in self.vars:
            return self.vars[name]
        else:
            return False

    def pack(self, ctx: Context):
        blob = []
        for name in self.vars:
            val = self.vars[name]
            strdx = ctx.strindx.add(name)
            blob.extend([strdx, val])
        return blob


# End File: varstab.py
