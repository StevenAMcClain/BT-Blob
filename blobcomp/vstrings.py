# File: vstrings.py   -- handle virtual led strings.  (maps onto physical strings).

from blobcomp.context import Context
from blobcomp.parserutils import pack_int


class VString:
    idx_idx = 0
    nam_idx = 1
    val_idx = 2
    pos_idx = 3

    array = []

    def __init__(self):
        self.idx = 1  # index number of next vstr to be defined.
        self.vstrtab = {}
        self.last_added = None
        self.last_phy = 0

    def add(self, context: Context, name: str, pos: str) -> bool:
        """
        add a new vstr (with name and position).
        :param context: context for parsing
        :type context: Context
        :param name: name of new vstr
        :type name: str
        :param pos: position in file.
        :type pos: str
        :return: True if a new vstr, False if vstr already exists.
        :rtype: bool
        """
        if name in self.vstrtab:
            spos = self.vstrtab[name][self.pos_idx]
            context.error(f"*** VString '{name}' is already defined here '{spos}'.")
            return False
        else:
            stdx = context.strindx.add(name)
            self.vstrtab[name] = [self.idx, stdx, [], pos]
            self.idx += 1
            self.last_added = name
            return True

    def extend_last_added(self, to_add):
        if self.last_added:
            rec = self.vstrtab[self.last_added]
            rec[self.val_idx].append(to_add)

    def pack_index(self) -> [int]:
        blob = []
        vstr_start = 1
        for vstr_name, vstr in self.vstrtab.items():
            vstr_len = len(vstr[self.val_idx])
            print(f"vstring '{vstr_name}' starts at {vstr_start}  len = {vstr_len}")
            blob.extend([vstr[self.nam_idx], vstr_start, vstr_len])
            vstr_start += vstr_len
        return blob

    def pack_array(self) -> [int]:
        blob = []
        for vstr_name, vstr in self.vstrtab.items():
            for item in vstr[self.val_idx]:
                # print(f"item {item}")
                v = pack_int(item)
                blob.append(v)
        # print(f"scene_blob: {blob}")
        return blob


def add_vstr(context, vstr_name):
    return context.vstring.add(context, vstr_name, context.pos())


def parse_vstr(context, spl) -> bool:
    result = True
    if spl[0] == ':vstr':
        scene_name = ' '.join(spl[1:])
        context.parser = parse_vstr if add_vstr(context, scene_name) else None
    else:
        phy = context.vstring.last_phy
        val = 0
        for x in spl:
            if ':' in x:
                v = x.split(':')
                if str.isdigit(v[0]):
                    phy = context.vstring.last_phy = int(v[0])
                    if str.isdigit(v[1]):
                        val = int(v[1])
                    else:
                        result = False
                else:
                    result = False
            else:
                if str.isdigit(x):
                    val = int(x)
                else:
                    result = False

            if result and val:
                context.vstring.extend_last_added((phy << 24) + val)
            else:
                result = False

    if not result:
        context.parser = None

    return result


# end file: vstring.py
