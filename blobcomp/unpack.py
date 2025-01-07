# File: unpack.py  -- unpack a binb file.

import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

from blobcomp.context import Context
from blobcomp.command import Cmd, printer
from blobcomp.strindx import unpack_strindx_string
from blobcomp.symboltable import SymbolTable
from blobcomp.parserutils import pack_int, unpack_four

from blobcomp.buildblob import __version__, HEADER_SIZE

BLOB_VERSION = __version__    # b'0.2b'


def empty_count(_) -> str:
    return ""


def scene_count(n: int) -> str:
    return f" #[{int(n / 2)}]"


def symtab_count(n: int) -> str:
    return f" #[{int(n / 2)}]"


def trig_count(n: int) -> str:
    return f" #[{int(n / 2)}]"


hlist = {
    "blobname": (0, empty_count),
    "phystrs": (1, empty_count),
    "strindx": (3, empty_count),
    "varstab": (5, symtab_count),
    "symtab": (7, symtab_count),
    "vstr_idx": (9, empty_count),
    "vstr_arr": (11, empty_count),
    "scn_idx": (13, scene_count),
    "scn_arr": (15, empty_count),
    "triggers": (17, trig_count),
    "program": (19, empty_count),
}


class Unpacker(tk.Frame):
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.tab_control = ttk.Notebook(self)
        self.tab_control.pack(fill=tk.BOTH, expand=True)

        self.tab_frames = []
        self.tab_texts = []
        self.writers = {}

        tab_names = ['output', 'header', 'phystrs', 'strindx', 'varstab', 'symtab',
                     'vstrings', 'scenes', 'triggers', 'disassemble', 'raw']

        for i, name in enumerate(tab_names):
            frame = ttk.Frame(self.tab_control)
            self.tab_control.add(frame, text=name)

            text = ScrolledText(frame, bg="black", fg="white")
            text.pack(fill=tk.BOTH, expand=True)

            self.tab_frames.append(frame)
            self.tab_texts.append(text)
            # self.writers[name] = lambda msg, end='\n': self.write_tab(i, msg, end)
            # ****************            Why doesn't this work?????    ^

        self.writers['output'] = lambda msg, end='\n': self.write_tab(0, msg, end)
        self.writers['header'] = lambda msg, end='\n': self.write_tab(1, msg, end)
        self.writers['phystrs'] = lambda msg, end='\n': self.write_tab(2, msg, end)
        self.writers['strindx'] = lambda msg, end='\n': self.write_tab(3, msg, end)
        self.writers['varstab'] = lambda msg, end='\n': self.write_tab(4, msg, end)
        self.writers['symtab'] = lambda msg, end='\n': self.write_tab(5, msg, end)
        self.writers['vstrings'] = lambda msg, end='\n': self.write_tab(6, msg, end)
        self.writers['scenes'] = lambda msg, end='\n': self.write_tab(7, msg, end)
        self.writers['triggers'] = lambda msg, end='\n': self.write_tab(8, msg, end)
        self.writers['disassemble'] = lambda msg, end='\n': self.write_tab(9, msg, end)
        self.writers['raw'] = lambda msg, end='\n': self.write_tab(10, msg, end)

    def hide_tabs(self):
        tabs = self.tab_control
        tabs.select(0)
        for tab in self.tab_frames[1:]:
            tabs.hide(tab)
        self.update()

    def show_tabs(self):
        tabs = self.tab_control
        for tab in self.tab_frames:
            tabs.add(tab)
        self.update()

    def clear_tab(self, tabnum):
        tab = self.tab_texts[tabnum]
        tab.delete('1.0', tk.END)

    def clear_all_tabs(self):
        for tab in self.tab_texts:
            tab.delete('1.0', tk.END)

    def write_tab(self, tabnum, msg, end='\n'):
        tab = self.tab_texts[tabnum]
        tab.insert(tk.END, msg + end)
        tab.see(tk.END)
        self.update()
        # print(f"{tabnum})  '{msg}'")

    def show_top(self, tabnum):
        tab = self.tab_texts[tabnum]
        tab.see('1.0')

    def show_all_tops(self):
        for tab in self.tab_texts:
            tab.see('1.0')

    def output_writer(self, msg, end='\n'):
        self.writers['output'](msg, end)


def disassemble(ctx: Context, blob_ints):
    def is_trigger() -> bool:
        triggers = ctx.triggers
        i = 0
        while i < len(triggers):
            if val == triggers[i + 1]:
                return True
            i = i + 2

        return False

    output = ctx.output
    output("disassemble:\n---- Start.")
    idx = 0
    ostr = ''
    for _ in range(len(blob_ints)):
        val = idx + 1
        sym_name = ctx.symtab.match_value(val)
        if sym_name:
            trig = "*" * 36 + ' ' if is_trigger() else ' ' * 37
            output(f"{trig}{sym_name}:")

        ostr = f"{idx + 1:08X}:\t{blob_ints[idx]:08X} "

        cmd = blob_ints[idx] & Cmd.cmd_mask
        flags = blob_ints[idx] & ~Cmd.cmd_mask

        if cmd in Cmd.cmdidx:
            name = Cmd.cmdidx[cmd]
            idx += 1
            args = printer(name)
            zzz = 0
            for _ in args:
                ostr = ostr + f"{blob_ints[idx + zzz]:08X} "
                zzz += 1

            z = 2 - zzz
            while z > 0:
                ostr = ostr + f"         "
                z = z - 1

            ostr = ostr + f"\t   {name}\t"

            if flags == 0:
                for arg in args:
                    ostr = ostr + f"{arg(ctx, blob_ints[idx])} "
                    idx += 1
                    if idx >= len(blob_ints):
                        break
            else:
                def dump_arg():
                    if is_var:
                        var_idx = blob_ints[idx] - 1
                        var_name_idx = ctx.varstab[var_idx * 2]
                        var_name = unpack_strindx_string(ctx.strindx, var_name_idx)
                        return '{' + f"{var_name}" + '} '
                    else:
                        return f"{arg(ctx, blob_ints[idx])} "

                if len(args) >= 1:
                    arg = args[0]
                    is_var = flags & Cmd.arg1_is_variable
                    ostr = ostr + dump_arg()
                    idx += 1
                    if idx >= len(blob_ints):
                        break

                if len(args) >= 2:
                    arg = args[1]
                    is_var = flags & Cmd.arg2_is_variable
                    ostr = ostr + dump_arg()
                    idx += 1
                    if idx >= len(blob_ints):
                        break

        if idx >= len(blob_ints):
            break
        output(ostr)
        ostr = ''

    output(ostr)
    output("---- Done.")


def unpack_uint32(val) -> int:
    rval = 0
    for ch in val[::-1]:
        rval = (rval * 256) + ch
    return rval


def next_int(b: bytes, i: int) -> int:
    return b[i] + (b[i + 1] << 8) + (b[i + 2] << 16) + (b[i + 3] << 24)


def unpack_bytes(b: bytes, n: int) -> [int]:
    r = []
    i = 0
    while i < n * 4:
        r.extend([next_int(b, i)])
        i = i + 4
    return r


def unpack_blob(unpacker, blob) -> (Context, [str], [str]):
    """
    unpack blob bytes and fill tab strings
    :param unpacker: unpacker object
    :type unpacker: Unpacker()
    :param blob: blob bytes
    :type blob: [bytes]
    :return: True if success
    :rtype: bool
    """
    tabs = unpacker.writers
    output = tabs['output']

    def unpack_blob_front() -> bool:
        def checksum() -> [int]:
            check = 0
            for b in body:
                check += int(b)
            # print(f"checksum is {check}")
            return pack_int(check)

        blob_cookie = blob[:4]
        if blob_cookie == b'BLOB':
            blob_version = blob[4:8]
            if blob_version.decode("utf-8") == BLOB_VERSION:
                blob_length = unpack_uint32(blob[8:12]) * 4
                body_length = len(blob[12:]) - 4
                if blob_length >= body_length:
                    if blob_length > body_length:
                        xs = body_length-blob_length
                        print(f"*** Excess chars {xs} '{blob[-xs:]}'")
                    body = blob[12:-4]
                    blob_checksum = unpack_uint32(blob[-4:])
                    calc_checksum = checksum()
                    if blob_checksum == calc_checksum:
                        bv = blob_version.decode('utf-8')
                        output(f"BLOB: Vers={bv}, body={body_length}, check=0x{blob_checksum:08X}[{blob_checksum}]\n")
                        return True
                    else: err = f"*** Bad Checksum: expected '{blob_checksum}' got '{calc_checksum}'"
                else: err = f"*** Bad Body Length: expected '{blob_length}' got '{body_length}'"
            else: err = f"*** Bad Version: expected '{BLOB_VERSION}' got '{blob_version}'"
        else: err = f"*** Bad Cookie: expected 'BLOB' got '{blob_cookie}'"
        output(err)
        return False

    def unpack_header(body) -> [int]:
        header = unpack_bytes(body, HEADER_SIZE)
        return header

    def dump_header(header) -> [int]:
        tab_output = tabs['header']

        for item in hlist:
            if item != 'blobname':
                i = hlist[item][0]
                c = hlist[item][1](header[i + 1])
                pad = ' ' * (12 - len(item))
                tab_output(f" {item}:{pad}start = {header[i + 0]}, size = {header[i + 1]}{c}")

        output(f"PhyStrs: {header[hlist['phystrs'][0] + 1]}.")
        output(f"Strings: {header[hlist['strindx'][0] + 1]} bytes.")
        output(f"Variables: {int(header[hlist['varstab'][0] + 1] / 2)}.")
        output(f"Symbols: {int(header[hlist['symtab'][0] + 1] / 2)}.")
        output(f"VStrings: {int(header[hlist['vstr_idx'][0] + 1] / 3)}.")
        output(f"Scenes: {int(header[hlist['scn_idx'][0] + 1] / 2)}.")
        output(f"Triggers: {int(header[hlist['triggers'][0] + 1] / 2)}.")
        output(f"Program: {header[hlist['program'][0] + 1]} bytes.")
        return header

    def unpack_phystrs(header: [int]):
        tab_output = tabs['phystrs']
        hidx = hlist['phystrs'][0]
        start = header[hidx] * 4
        size = header[hidx + 1]
        phystrs = unpack_bytes(blob_body[start:], size)
        i = 0
        while i < size:
            pstr = phystrs[i]
            nled = phystrs[i + 1]
            tab_output(f"{int(1 + (i / 2))})  {pstr=}, {nled=}")
            i = i + 2
        return phystrs

    def unpack_strindx(header: [int]):
        tab_output = tabs['strindx']
        hidx = hlist['strindx'][0]
        start = header[hidx] * 4
        size = header[hidx + 1]
        strx = blob_body[start:start + (size * 4)]
        spl = strx.split(b'\x00')
        xspl = [x for x in spl if x != b'']
        i = 1
        idx = 1
        for item in xspl:
            tab_output(f" {i})  idx = {idx}, val = {item}")
            idx = idx + len(item)
            idx = idx + (3 - idx % 4)
            i = i + 1
        return strx

    def unpack_varstab(header: [int], stdx):
        tab_output = tabs['varstab']
        hidx = hlist['varstab'][0]
        start = header[hidx] * 4
        size = header[hidx + 1]
        vars_bytes = blob_body[start:start + (size * 4)]
        vtab = unpack_bytes(vars_bytes, size)
        i = 0
        n = int(len(vtab) / 2)
        for _ in range(n):
            varname = unpack_strindx_string(stdx, vtab[i])
            val = vtab[i + 1]
            tab_output(f"{int(1 + (i / 2))})  {varname} {val}")
            i = i + 2
        return vtab

    def unpack_symtab(header: [int], stdx) -> [int]:
        tab_output = tabs['symtab']
        hidx = hlist['symtab'][0]
        start = (header[hidx] * 4)
        size = header[hidx + 1]
        symtab_bytes = blob_body[start:start + (size * 4)]
        symt = unpack_bytes(symtab_bytes, size)
        symbol_table = SymbolTable()
        i = 0
        for _ in range(int(size / 2)):
            symname = unpack_strindx_string(stdx, symt[i])
            val = symt[i + 1]
            tab_output(f"{int(1 + (i / 2))})   name = '{symname}'[{symt[i]}], val = {val}")
            symbol_table.add(context, symname, val, "blob")
            i = i + 2
        return symbol_table

    def unpack_vstrings(header: [int]):
        stdx = context.strindx
        tab_output = tabs['vstrings']
        hidx = hlist['vstr_idx'][0]
        start = (header[hidx] * 4)
        size = header[hidx + 1]
        vstring_bytes = blob_body[start:start + (size * 4)]
        b = unpack_bytes(vstring_bytes, size)
        i = 0
        for _ in range(int(size / 3)):
            st = unpack_strindx_string(stdx, b[i])
            start = b[i + 1]
            stlen = b[i + 2]
            tab_output(f"{int(1 + (i / 3))})   name='{st}' {b[i]}, start={start}, len={stlen}")
            i = i + 3

        tab_output("***")

        hidx = hlist['vstr_arr'][0]
        astart = header[hidx] * 4
        asize = header[hidx + 1]
        scna = unpack_bytes(blob_body[astart:], asize)

        i = 0
        for _ in range(int(size / 3)):
            st = unpack_strindx_string(stdx, b[i])
            xstart = b[i + 1]
            xstlen = b[i + 2]
            tab_output(f"{st}:\n  ", end='')
            last_phy = 0
            x = xstart - 1
            for _ in range(xstlen):
                nphy = scna[x] >> 24
                idx = scna[x] & 0x00FFFFFF
                if last_phy != nphy:
                    last_phy = nphy
                    tab_output(f"{nphy}:{idx} ", end='')
                else:
                    tab_output(f"{idx} ", end='')
                x = x + 1
            tab_output("\n")
            i = i + 3

    def unpack_scene_index(header: [int], stdx):
        tab_output = tabs['scenes']
        hidx = hlist['scn_idx'][0]
        start = header[hidx] * 4
        size = header[hidx + 1]
        scns = unpack_bytes(blob_body[start:], size)
        name_list = []
        i = 0
        for _ in range(int(size / 2)):
            scene_name = unpack_strindx_string(stdx, scns[i])
            name_list.append(scene_name)
            tab_output(f"{1 + int(i/2)})   scene = '{scene_name}' {scns[i]}, val = {scns[i + 1]}")
            i = i + 2
        return scns, name_list

    def unpack_scene_array(header: [int], strindx, scenes: [int]):
        tab_output = tabs['scenes']
        hidx = hlist['scn_arr'][0]
        start = header[hidx] * 4
        size = header[hidx + 1]
        scna = unpack_bytes(blob_body[start:], size)
        tab_output("\n***\n")
        j = 0
        i = 1
        for item in scna:
            if j < len(scenes) and i == scenes[j + 1]:
                st = unpack_strindx_string(strindx, scenes[j])
                tab_output(f"{i} : {st}")
                j = j + 2
            i = i + 1
            a, b, c, d = unpack_four(item)
            if a != 0 and (b == c == d == 0):
                if a == 255:
                    tab_output("    end\n")
                elif a == 254:
                    tab_output("    end all\n")
                elif a == 253:
                    tab_output("    end last\n")
                else:
                    tab_output(f"    <<{a}>>\n")
            elif a == 0xFC:  # handle skip
                tab_output(f"     skip {b:02X} {c:02X} {d:02X}")
            else:
                if a == 0:
                    tab_output(f"     {b:02X} {c:02X} {d:02X}")
                else:
                    tab_output(f"     {b:02X} {c:02X} {d:02X} * {a:02X}")
        return scna

    def unpack_triggers(header: [int], symt: SymbolTable):
        tab_output = tabs['triggers']
        hidx = hlist['triggers'][0]
        start = header[hidx] * 4
        size = header[hidx + 1]
        triggers = unpack_bytes(blob_body[start:], size)
        trigger_name_list = []
        i = 0
        while i < size:
            key = triggers[i]
            val = triggers[i + 1]
            stv = symt.match_value(val)
            trigger_name_list.append([stv])
            tab_output(f"{int(1 + (i / 2))})  {key=}, {val=} '{stv}'")
            i = i + 2
        return triggers, trigger_name_list

    def unpack_disassemble(header: [int], ctx: Context):
        hidx = hlist['program'][0]
        start = header[hidx] * 4
        size = header[hidx + 1]
        program = unpack_bytes(blob_body[start: start + (size * 4)], size)
        context.output = tabs['disassemble']
        disassemble(ctx, program)
        context.output = tabs['output']

    def unpack_raw():
        tab_output = tabs['raw']
        size = int(len(blob) / 4)
        body = unpack_bytes(blob, size)
        per_line = 4
        out = [(body[i:i + per_line]) for i in range(0, len(body), per_line)]
        for i, item in enumerate(out):
            s = f"{i:08X}:"
            for x in item:
                s = s + f"\t{x:08X}"
            tab_output(s)

# ------------------------------------ Starts here!
    if unpack_blob_front():
        blob_body = blob[12:-4]
        head = unpack_header(blob_body)
        if head:
            context = Context()
            context.output = tabs['output']
            strndx = context.strindx = unpack_strindx(head)
            name = unpack_strindx_string(strndx, head[hlist['blobname'][0]])
            tabs['header'](f"Blob Name: '{name}'")
            dump_header(head)
            context.phystrs = unpack_phystrs(head)
            context.varstab = unpack_varstab(head, strndx)
            symtab = context.symtab = unpack_symtab(head, strndx)
            unpack_vstrings(head)
            scene_index, scene_name_list = unpack_scene_index(head, strndx)
            context.scenetab = scene_index
            context.scenelib = unpack_scene_array(head, strndx, scene_index)
            context.triggers, trigger_name_list = unpack_triggers(head, symtab)
            unpack_disassemble(head, context)
            unpack_raw()
            unpacker.show_all_tops()
            return context, scene_name_list, trigger_name_list
    return None, [], []


class UnpackWindow:
    def show(self):
        self.window.deiconify()    # show window

    def hide(self):
        self.window.withdraw()     # hide window

    def on_closing_window(self):
        # print("CLOSE UNPACK WINDOW")
        self.hide()

    def __init__(self, config):
        win = self.window = tk.Toplevel()
        geometry = config.get('unpacker_geometry', '208x378+0+0')
        win.geometry(geometry)
        win.withdraw()     # hide window
        win.title("Blob Viewer")
        win.protocol("WM_DELETE_WINDOW", self.on_closing_window)

        self.unpacker = Unpacker(win)
        self.unpacker.pack(fill=tk.BOTH, expand=True)


def process_blob_rxbuff(buff, unpacker) -> (Context, [], []):
    if len(buff):
        front = buff[0][:8]
        if front == b'BLOB0.2c':
            rest = buff[0][8:]
            out = [(rest[i:i + 2]) for i in range(0, len(rest), 2)]
            out2 = [int(x, 16) for x in out]
            lenb = (int(len(out2) / 4)).to_bytes(4, 'little')
            chek = sum(out2)
            out2b = front + lenb + bytes(out2) + chek.to_bytes(4, 'little')
            unpacker.clear_all_tabs()
            upctx, scene_names, trigger_names = unpack_blob(unpacker, out2b)
            if upctx:
                unpacker.show_tabs()
            # print(out2b)
            return upctx, scene_names, trigger_names
        else:
            output = unpacker.writers['output']
            output(f"Invalid front: expected b'BLOB0.2c', got '{front}'")
    return None, [], []
    # bytes(flatten(buff))
    # print("here")

# EndFile: unpack.py
