# File: unpack.py  -- unpack a binb file.

import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

from blobcomp.context import Context
from blobcomp.command import Cmd, printer
from blobcomp.strindx import unpack_strindx_string
from blobcomp.symboltable import SymbolTable
from blobcomp.parserutils import pack_int, unpack_four


class Unpacker(tk.Frame):
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.tab_control = ttk.Notebook(self)
        self.tab_control.pack(fill=tk.BOTH, expand=True)

        tab_names = ['output', 'header', 'strindx', 'symtab', 'vstrings', 'scenes', 'triggers', 'disassemble', 'raw']
        self.tab_frames = []
        self.tab_texts = []
        self.writers = {}
        for i, name in enumerate(tab_names):
            frame = ttk.Frame(self.tab_control)
            self.tab_control.add(frame, text=name)

            text = ScrolledText(frame, bg="black", fg="white")
            text.pack(fill=tk.BOTH, expand=True)

            self.tab_frames.extend([frame])
            self.tab_texts.extend([text])
            # self.writers[name] = lambda msg, end='\n': self.write_tab(i, msg, end)

        self.writers['output'] = lambda msg, end='\n': self.write_tab(0, msg, end)
        self.writers['header'] = lambda msg, end='\n': self.write_tab(1, msg, end)
        self.writers['strindx'] = lambda msg, end='\n': self.write_tab(2, msg, end)
        self.writers['symtab'] = lambda msg, end='\n': self.write_tab(3, msg, end)
        self.writers['vstrings'] = lambda msg, end='\n': self.write_tab(4, msg, end)
        self.writers['scenes'] = lambda msg, end='\n': self.write_tab(5, msg, end)
        self.writers['triggers'] = lambda msg, end='\n': self.write_tab(6, msg, end)
        self.writers['disassemble'] = lambda msg, end='\n': self.write_tab(7, msg, end)
        self.writers['raw'] = lambda msg, end='\n': self.write_tab(8, msg, end)

    def hide_tabs(self):
        tabs = self.tab_control
        tabs.select(0)
        for tab in self.tab_frames[1:]:
            tabs.hide(tab)
        # self.update()

    def show_tabs(self):
        tabs = self.tab_control
        for tab in self.tab_frames:
            tabs.add(tab)
        # self.update()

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

    def output_writer(self, msg):
        self.writers['output'](msg)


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
            if is_trigger():
                trig = "************************************ "
            else:
                trig = "                                     "

            output(f"{trig}{sym_name}:")

        ostr = f"{idx + 1:08X}:\t{blob_ints[idx]:08X} "

        if blob_ints[idx] in Cmd.cmdidx:
            name = Cmd.cmdidx[blob_ints[idx]]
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

            for arg in args:
                ostr = ostr + f"{arg(ctx, blob_ints[idx])} "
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


def unpack_blob(tabs, blob) -> bool:
    """
    unpack blob bytes and fill tab strings
    :param tabs: list of tabs
    :type tabs: [tabstrings]
    :param blob: blob bytes
    :type blob: [bytes]
    :return: True if success
    :rtype: bool
    """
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
            if blob_version == b'0.2a':
                blob_length = unpack_uint32(blob[8:12]) * 4
                body_length = len(blob[12:]) - 4
                if blob_length == body_length:
                    body = blob[12:-4]
                    blob_checksum = unpack_uint32(blob[-4:])
                    calc_checksum = checksum()
                    if blob_checksum == calc_checksum:
                        bv = blob_version.decode('utf-8')
                        output(f"BLOB: Vers= {bv}, len= {body_length}, check= 0x{blob_checksum:08X}[{blob_checksum}]\n")
                        return True
                    else: err = f"*** Bad Checksum: expected '{blob_checksum}' got '{calc_checksum}'"
                else: err = f"*** Bad Body Length: expected '{blob_length}' got '{body_length}'"
            else: err = f"*** Bad Version: expected '0.2a' got '{blob_version}'"
        else: err = f"*** Bad Cookie: expected 'BLOB' got '{blob_cookie}'"
        output(err)
        return False

    def unpack_header(body) -> [int]:

        def empty_count(_) -> str:
            return ""

        def scene_count(n: int) -> str:
            return f" #[{int(n / 2)}]"

        def symtab_count(n: int) -> str:
            return f" #[{int(n / 2)}]"

        def trig_count(n: int) -> str:
            return f" #[{int(n / 2)}]"

        head_out = tabs['header']
        headr = unpack_bytes(body, 16)
        # print(headr)

        hlist = {
            "strindx": (0, empty_count),
            "symtab": (2, symtab_count),
            "vstr_idx": (4, empty_count),
            "vstr_arr": (6, empty_count),
            "scn_idx": (8, scene_count),
            "scn_arr": (10, empty_count),
            "triggers": (12, trig_count),
            "program": (14, empty_count),
        }
        for item in hlist:
            i = hlist[item][0]
            c = hlist[item][1](headr[i + 1])
            pad = ' ' * (12 - len(item))
            head_out(f" {item}:{pad}start = {headr[i + 0]}, size = {headr[i + 1]}{c}")

        output(f"Scenes: {int(headr[9] / 2)}.")
        output(f"Symbols: {int(headr[3] / 2)}.")
        output(f"Strings: {headr[1]} bytes.")
        output(f"VStrings: {headr[5]}.")
        output(f"Triggers: {int(headr[13] / 2)}.")
        output(f"Program: {headr[15]} bytes.")

        return headr

    def unpack_strindx(header: [int]):
        strindx_out = tabs['strindx']
        start = header[0] * 4
        strx = blob_body[start:start + (header[1] * 4)]
        spl = strx.split(b'\x00')
        xspl = [x for x in spl if x != b'']
        i = 1
        idx = 1
        for item in xspl:
            strindx_out(f" {i})  idx = {idx}, val = {item}")
            idx = idx + len(item)
            idx = idx + (3 - idx % 4)
            i = i + 1
        return strx

    def unpack_symtab(header: [int], stdx) -> [int]:
        scenes_out = tabs['symtab']
        start = (header[2] * 4)
        size = header[3]
        symtab_bytes = blob_body[start:start + (size * 4)]
        symt = unpack_bytes(symtab_bytes, size)
        symbol_table = SymbolTable()
        i = 0
        for _ in range(int(size / 2)):
            name = unpack_strindx_string(stdx, symt[i])
            val = symt[i + 1]
            scenes_out(f"{int(1 + (i / 2))})   name = '{name}'[{symt[i]}], val = {val}")
            symbol_table.add(name, val, "blob")
            i = i + 2
        return symbol_table

    def unpack_vstrings(header: [int]):
        vstrings_out = tabs['vstrings']
        start = (header[4] * 4)
        size = header[5]
        vstring_bytes = blob_body[start:start + (size * 4)]
        b = unpack_bytes(vstring_bytes, size)
        i = 0
        for _ in range(int(size / 2)):
            val = b[i + 1]
            vstrings_out(f"{int(1 + (i / 2))})   name = {b[i]}, val = {val}")
            i = i + 2

    def unpack_scene_index(header: [int], stdx):
        scenes_out = tabs['scenes']
        start = header[8] * 4
        size = header[9]
        scns = unpack_bytes(blob_body[start:], size)
        i = 0
        for _ in range(int(size / 2)):
            st = unpack_strindx_string(stdx, scns[i])
            scenes_out(f"{1 + int(i/2)})   scene = '{st}' {scns[i]}, val = {scns[i + 1]}")
            i = i + 2
        return scns

    def unpack_scene_array(header: [int], strindx, scenes: [int]):
        scenes_out = tabs['scenes']
        start = header[10] * 4
        size = header[11]
        scna = unpack_bytes(blob_body[start:], size)
        scenes_out("\n***\n")
        j = 0
        i = 1
        for item in scna:
            if j < len(scenes) and i == scenes[j + 1]:
                st = unpack_strindx_string(strindx, scenes[j])
                scenes_out(f"{i} : {st}")
                j = j + 2
            i = i + 1
            a, b, c, d = unpack_four(item)
            if a != 0 and (b == c == d == 0):
                if a == 255:
                    scenes_out("    end\n")
                elif a == 254:
                    scenes_out("    end all\n")
                elif a == 253:
                    scenes_out("    end last\n")
                else:
                    scenes_out(f"    <<{a}>>\n")
            elif a == 0xFC:  # handle skip
                scenes_out(f"     skip {b:02X} {c:02X} {d:02X}")
            else:
                if a == 0:
                    scenes_out(f"     {b:02X} {c:02X} {d:02X}")
                else:
                    scenes_out(f"     {b:02X} {c:02X} {d:02X} * {a:02X}")
        return scna

    def unpack_triggers(header: [int], symt: SymbolTable):
        trig_out = tabs['triggers']
        start = header[12] * 4
        size = header[13]
        triggers = unpack_bytes(blob_body[start:], size)
        i = 0
        while i < size:
            key = triggers[i]
            val = triggers[i + 1]
            stv = symt.match_value(val)
            trig_out(f"{int(1 + (i / 2))})  key =  {key}, val = {val} '{stv}'")
            i = i + 2
        return triggers

    def unpack_disassemble(header: [int], ctx: Context):
        start = header[14] * 4
        size = header[15]
        program = unpack_bytes(blob_body[start: start + (size * 4)], size)
        disassemble(ctx, program)

    def unpack_raw():
        raw_out = tabs['raw']
        size = int(len(blob) / 4)
        body = unpack_bytes(blob, size)
        per_line = 4
        out = [(body[i:i + per_line]) for i in range(0, len(body), per_line)]
        for i, item in enumerate(out):
            s = f"{i:08X}:"
            for x in item:
                s = s + f"\t{x:08X}"
            raw_out(s)

# ------------------------------------ Starts here!
    if unpack_blob_front():
        blob_body = blob[12:-4]
        head = unpack_header(blob_body)
        if head:
            context = Context()
            context.output = tabs['disassemble']
            context.strindx = strndx = unpack_strindx(head)
            context.symtab = symtab = unpack_symtab(head, strndx)
            unpack_vstrings(head)
            context.scenetab = scnes = unpack_scene_index(head, strndx)
            context.scenelib = unpack_scene_array(head, strndx, scnes)
            context.triggers = unpack_triggers(head, symtab)
            unpack_disassemble(head, context)
            unpack_raw()
            return True
    return False

# EndFile: unpack.py
