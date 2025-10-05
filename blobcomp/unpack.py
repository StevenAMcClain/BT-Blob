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

from blobcomp.varstab import bytes_to_float, var_type_to_str, internal_list_idx_map, VAR_TYPE_MASK,\
                             VAR_TYPE_INT, VAR_TYPE_UINT, VAR_TYPE_LONG, VAR_TYPE_FLOAT, VAR_TYPE_DOUBLE,\
                             VAR_INTERNAL_FLAG

BLOB_VERSION = __version__    # b'0.2b'

SCENE_REC_SIZE = 2
SYM_REC_SIZE = 2
TRIG_REC_SIZE = 2
VAR_REC_SIZE = 4
VSTR_REC_SIZE = 3


def print_ascii(x):
    result = ""
    ub = x.to_bytes(4, 'little')
    for xx in ub:
        sx = chr(xx)
        if sx.isprintable():
            result += sx
        else:
            result += '.'
    return result


def empty_count(_) -> str:
    return ""


def record_count(n: int, d) -> str:
    return f" #[{int(n / d)}]"


hlist = {
    "blobname": (0, empty_count),
    "phystrs": (1, empty_count),
    "strindx": (3, empty_count),
    "varstab": (5, record_count, VAR_REC_SIZE),
    "symtab": (7, record_count, SYM_REC_SIZE),
    "vstr_idx": (9, empty_count),
    "vstr_arr": (11, record_count, VSTR_REC_SIZE),
    "scn_idx": (13, record_count, SCENE_REC_SIZE),
    "scn_arr": (15, empty_count),
    "triggers": (17, record_count, TRIG_REC_SIZE),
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

        if cmd in Cmd.cmd_idx:
            name = Cmd.cmd_idx[cmd]
            idx += 1
            args = printer(name)
            zzz = 0
            for _ in args:
                ostr = ostr + f"{blob_ints[idx + zzz]:08X} "
                zzz += 1

            z = 2 - zzz
            while z > 0:
                ostr = ostr + "         "
                z = z - 1

            ostr = ostr + f"\t   {name}\t"

            if flags == 0:
                for arg in args:
                    ostr = ostr + f"{arg(ctx, blob_ints[idx])} "
                    idx += 1
                    if idx >= len(blob_ints):
                        break
            else:
                def get_var_name(var_idx) -> str:
                    if var_idx & VAR_INTERNAL_FLAG:
                        if var_idx in internal_list_idx_map:
                            return f"{{{internal_list_idx_map[var_idx]}}}"
                    else:
                        varstab = ctx.varstab
                        i = 0
                        while i < len(varstab):
                            if varstab[i + 1] == var_idx:
                                var_name_idx = varstab[i]
                                if var_name_idx:
                                    var_name = unpack_strindx_string(ctx.strindx, var_name_idx)
                                    return f"{{{var_name}}} "
                            i += VAR_REC_SIZE
                    return "{BADVAR}"

                def dump_arg():
                    if is_var:
                        # var_idx = blob_ints[idx] - 1
                        var_idx = blob_ints[idx]
                        return get_var_name(var_idx)
                    else:
                        return f"{arg(ctx, blob_ints[idx])} "

                if len(args) >= 1:
                    arg = args[0]
                    is_var = flags & Cmd.arg1_is_variable
                    ostr += dump_arg()
                    idx += 1
                    if idx >= len(blob_ints):
                        break

                if len(args) >= 2:
                    arg = args[1]
                    is_var = flags & Cmd.arg2_is_variable
                    ostr += dump_arg()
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

        # def decode_bytes(b):
        #     pairs = [b[i:i + 2] for i in range(0, len(b), 2)]
        #     return [chr(int(r.decode('utf-8'), 16)) for r in pairs]

        # blob_cookie = decode_bytes(blob[:4])
        blob_cookie = blob[:4]
        if blob_cookie == b'BLOB':
            # blob_version = decode_bytes(blob[4:8])
            blob_version = blob[4:8].decode("utf-8")
            # if blob_version.decode("utf-8") == BLOB_VERSION:
            if blob_version == BLOB_VERSION:
                blob_length = unpack_uint32(blob[8:12]) * 4
                blob_checksum = unpack_uint32(blob[12:16])
                actual_length = len(blob[16:])
                if actual_length >= blob_length:
                    if actual_length > blob_length:
                        xs = actual_length - blob_length
                        print(f"*** Excess chars {xs} '{blob[-xs:]}'")
                    body = blob[16:]
                    calc_checksum = checksum()
                    if blob_checksum == calc_checksum:
                        # bv = blob_version.decode('utf-8')
                        bv = blob_version
                        output(f"BLOB: Vers={bv}, body={actual_length}, check=0x{blob_checksum:08X}[{blob_checksum}]\n")
                        return True
                    else: err = f"*** Bad Checksum: expected '{blob_checksum}' got '{calc_checksum}'"
                else: err = f"*** Bad Body Length: expected '{blob_length}' got '{actual_length}'"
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
                if len(hlist[item]) == 2:
                    i, f = hlist[item]
                    c = f(header[i + 1])
                else:
                    i, f, n = hlist[item]
                    c = f(header[i + 1], n)

                pad = ' ' * (12 - len(item))
                tab_output(f" {item}:{pad}start = {header[i + 0]}, size = {header[i + 1]}{c}")

        # output(f"PhyStrs: {header[hlist['phystrs'][0] + 1]}.")
        output(f"PhyStrs: {header[hlist['phystrs'][0]]}.")
        output(f"Strings: {header[hlist['strindx'][0] + 1]} bytes.")
        output(f"Variables: {int(header[hlist['varstab'][0] + 1] / VAR_REC_SIZE)}.")
        output(f"Symbols: {int(header[hlist['symtab'][0] + 1] / SYM_REC_SIZE)}.")
        output(f"VStrings: {int(header[hlist['vstr_idx'][0] + 1] / VSTR_REC_SIZE)}.")
        output(f"Scenes: {int(header[hlist['scn_idx'][0] + 1] / SCENE_REC_SIZE)}.")
        output(f"Triggers: {int(header[hlist['triggers'][0] + 1] / TRIG_REC_SIZE)}.")
        output(f"Program: {header[hlist['program'][0] + 1]} uint32_t.")
        return header

    def unpack_phystrs(header: [int]):
        tab_output = tabs['phystrs']
        tab_output('')
        hidx = hlist['phystrs'][0]
        start = header[hidx] * 4
        size = header[hidx + 1]
        phystrs = unpack_bytes(blob_body[start:], size)
        num_phys = phystrs[0]
        i = 1
        total_num_leds = 0
        while i <= num_phys:
            num_leds = phystrs[i]
            total_num_leds = total_num_leds + num_leds
            tab_output(f" phy {i} has {num_leds} leds.")
            i = i + 1
        tab_output('')
        tab_output(f"Total: {total_num_leds} leds.")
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
            s = item.decode('utf-8')
            tab_output(f" {idx}) '{s}'")
            idx = idx + len(item)
            idx = idx + (3 - idx % 4)
            i = i + 1
        return strx

    def unpack_varstab(header: [int], stdx):
        def dump_varstab(title: str, is_local: bool):
            tab_output(title)
            i = 0
            for _ in range(num_vars):
                idx = vtab[i + 1]
                if (is_local and idx < 100) or (not is_local and idx >= 100):
                    varname = unpack_strindx_string(stdx, vtab[i])
                    var_type = vtab[i + 2]
                    var_type_name = var_type_to_str(var_type)
                    var_type_type = var_type & 0xFFFF

                    val = vtab[i + 3]                         # int
                    if var_type_type == VAR_TYPE_UINT:        # uint
                        if val:
                            val = val - (1 << 32)
                    elif var_type_type == VAR_TYPE_FLOAT:     # float
                        val = bytes_to_float(val)

                    idx &= VAR_TYPE_MASK
                    tab_output(f"{idx}) {varname} <{var_type_name}> {val}")

                i = i + VAR_REC_SIZE

        tab_output = tabs['varstab']
        hidx = hlist['varstab'][0]
        start = header[hidx] * 4
        size = header[hidx + 1]
        vars_bytes = blob_body[start:start + (size * 4)]
        vtab = unpack_bytes(vars_bytes, size)
        num_vars = int(len(vtab) / VAR_REC_SIZE)
        dump_varstab("Local Variables:", True)
        dump_varstab("\nGlobal Variables:", False)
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
            sym_name = unpack_strindx_string(stdx, symt[i])
            val = symt[i + 1]
            tab_output(f"{int(1 + (i / 2))})   name = '{sym_name}'[{symt[i]}], val = {val}")
            symbol_table.add(context, sym_name, val, "blob")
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
        trigger_names = []
        i = 0
        while i < size:
            key = triggers[i]
            val = triggers[i + 1]
            stv = symt.match_value(val)
            trigger_names.append([stv])
            tab_output(f"{int(1 + (i / 2))})  {key=}, {val=} '{stv}'")
            i = i + 2
        return triggers, trigger_names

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
            s = s + "\t\t"
            for x in item:
                s = s + print_ascii(x)
            tab_output(s)

# ------------------------------------ Starts here!
    if unpack_blob_front():
        blob_body = blob[16:]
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
        if buff == b'<<NONE>>\n':
            output = unpacker.writers['output']
            output(f"No blob to process!")
        else:
            front = buff[:8]
            if front == b'BLOB0.2d':
                upctx, scene_names, trigger_names = unpack_blob(unpacker, buff)
                if upctx:
                    unpacker.show_tabs()
                # print(out2b)
                return upctx, scene_names, trigger_names
            else:
                output = unpacker.writers['output']
                output(f"GET BLOB: expected b'BLOB0.2d', got '{front}'")
    return None, [], []
    # bytes(flatten(buff))
    # print("here")

# EndFile: unpack.py
