""" blob builder - turn blob text file into binary blob file """
__author__ = "Steven A. McClain"
__version__ = "0.1a"

from blobcomp.context import Context


class SymbolTable:
    idx_idx = 0
    val_idx = 1
    pos_idx = 2

    unresolved_flag = (1 << 31)

    def __init__(self):
        self.idx = 1      # index number of next sym to be defined.
        self.syms = {}

    def add(self, name: str, value: int, pos: str) -> int:
        """
        Add a new symbol.
        :param name: name of symbol to add.
        :type name: str
        :param value: value for symbol.
        :type value: int
        :param pos: filename and line number that symbol was created on.
        :type pos: string
        :return: index of symbol or value is 0 or value.
        :rtype: int
        """
        if name in self.syms:
            sym = self.syms[name]
            idx = sym[self.idx_idx]
            if sym[self.val_idx] == 0:
                self.syms[name] = sym[self.idx_idx], value, pos
            else:
                spos = sym[self.pos_idx]
                print(f"*** Symbol '{name}' is already defined here {spos}.")
        else:
            # print(f"add sym '{name}' value = {value}, pos = {pos}")
            idx = self.idx
            self.syms[name] = (idx, value, pos)
            self.idx = idx + 1
        return (idx | self.unresolved_flag) if value == 0 else value

    def idx_sym(self, idx) -> int:
        """
        return a symbol value given an index.
        :param idx: index of symbol to find.
        :type idx: int
        :return: value for symbol or zero.
        :rtype: int
        """
        for idx_name in self.syms:
            sym = self.syms[idx_name]
            if idx == sym[self.idx_idx]:
                return sym[self.val_idx]
        return 0

    def match_value(self, val):
        for sym_name in self.syms:
            sym = self.syms[sym_name]
            if val == sym[self.val_idx]:
                return sym_name
        return ""

    def ref(self, name, pos) -> int:
        """
        Look up a symbol value and create reference if symbol is undefined.
        :param name: name of symbol to add.
        :type name: str
        :param pos: filename and line number that symbol was referenced on.
        :type pos: str
        :return: value for symbol or 0 if reference was created.
        :rtype: int
        """
        if name in self.syms:
            sym = self.syms[name]
            idx = sym[self.idx_idx]
            val = sym[self.val_idx]
            return (idx | self.unresolved_flag) if val == 0 else val      # return symbol value.
        else:
            return self.add(name, 0, pos)

    def unresolved(self, output) -> bool:
        """
        list all unresolved symbols
        :return: True if there are unresolved symbols.
        :rtype: bool
        """
        is_first = True
        got_one = False

        for sym_name in self.syms:
            sym = self.syms[sym_name]
            if sym[self.val_idx] == 0:
                if is_first:
                    is_first = False
                    output("\nUnresolved references:\n")
                output(f"\t'{sym_name}' {sym[self.pos_idx]}\n")
                got_one = True

        output("\n" if got_one else f"\nFully resolved.\n")
        return got_one

    def pack(self, context: Context):
        result = []
        strindx = context.strindx
        for sym_name in self.syms:
            sym = self.syms[sym_name]
            stdx = strindx.add(sym_name)
            result.extend([stdx, sym[self.val_idx]])
        return result


# ##############################################
#
# from os import path
#
#
# BLOB_BASE_DIRECTORY = 'blobs/'
# BLOB_EXTENSION = '.blob'
# BINB_EXTENSION = '.binb'
# BLIB_EXTENSION = '.blib'
#
# FLAG_SKIP = 0xFC
# MAX_SKIP_VAL = 250
#
# def blob_filename(name: str) -> str:
#     return f"{BLOB_BASE_DIRECTORY}{name}{BLOB_EXTENSION}"
#
#
# def binb_filename(name: str) -> str:
#     return f"{BLOB_BASE_DIRECTORY}{name}{BINB_EXTENSION}"
#
# def blib_filename(name: str) -> str:
#     return f"{BLOB_BASE_DIRECTORY}{name}{BLIB_EXTENSION}"
#
#
# def _only_(a: str, b: str) -> bool:
#     """
#     returns true if all characters in string are in b.
#     :param a: string to check
#     :type a: str
#     :param b: digits list
#     :type b: str
#     :return: true if all are valid digits. includes '.' and '-'
#     :rtype: bool
#     """
#     for ch in a:
#         if ch not in b:
#             return False
#     return True
#
#
# def only_int_digits(a: str) -> bool:
#     return _only_(a, "0123456789")
#
#
# def only_signed_digits(a: str) -> bool:
#     return _only_(a, "-0123456789")
#
#
# def only_float_digits(a: str) -> bool:
#     return _only_(a, ".-0123456789")
#
#
# def strip_comments(line):
#     """
#     strip the comments from a string
#     :param line: input line.
#     :type line: str
#     :return: line with comments stripped.
#     :rtype: str
#     """
#     idx = line.find('#')
#     line = line[:idx] if idx >= 0 else line
#     return line.strip()
#
#
# def to_bytes(alist: [int]) -> bytes:
#     def four_bytes(i):
#         return (i & 0xFFFFFFFF).to_bytes(4, 'little')
#
#     result = []
#     for item in alist:
#         result += four_bytes(item)
#
#     return bytes(result)
#
#
# def pack_four(a, b, c, d):
#     # return (a << 24) + (b << 16) + (c << 8) + d
#     return (d << 24) + (c << 16) + (b << 8) + a
#
#
# def pack_int(i: int):
#     return pack_four((i & 0xFF),
#                      (i & 0xFF00) >> 8,
#                      (i & 0xFF0000) >> 16,
#                      (i & 0xFF000000) >> 24)
#     # return pack_four((i & 0xFF000000) >> 24,
#     #                  (i & 0xFF0000) >> 16,
#     #                  (i & 0xFF00) >> 8,
#     #                  (i & 0xFF))
#
#
# def flatten(alist: []) -> []:
#     """
#     flatten a list of lists into a single list
#     :param alist: original list
#     :type alist: list
#     :return: new flattened list
#     :rtype: list
#     """
#     flat_list = []
#     for row in alist:
#         flat_list += [row] if isinstance(row, int) else row
#     return flat_list
#
#
# class SceneTable:
#     idx_idx = 0
#     val_idx = 1
#     pos_idx = 2
#
#     def __init__(self):
#         self.idx = 1      # index number of next scene to be defined.
#         self.scene = (self.idx, [], "<undefined>")
#         self.scenetab = {}
#
#     def add(self, name: str, pos: str) -> bool:
#         """
#         add a new scene (with name and position).
#         :param name: name of new scene
#         :type name: str
#         :param pos: position in file.
#         :type pos: str
#         :return: True if a new scene, False if scene already exists.
#         :rtype: bool
#         """
#         if name in self.scenetab:
#             spos = self.scenetab[name][self.pos_idx]
#             print(f"*** Scene '{name}' is already defined here '{spos}'.")
#             return False
#         else:
#             self.scene = [self.idx, [], pos]
#             self.idx += 1
#             self.scenetab[name] = self.scene
#             return True
#
#     def extend(self, to_add):
#         self.scene[self.val_idx].extend([to_add])
#
#     def pack_index(self) -> [int]:
#         blob = []
#         scene_len = 1
#         for scene_name in self.scenetab:
#             scene = self.scenetab[scene_name]
#             print(f"scene '{scene_name}' starts at {scene_len}")
#             blob.extend([scene_len])
#             scene_len += len(scene[self.val_idx])
#         blob.extend([0])
#         print(f"scene_index: {blob}")
#         return blob
#
#     def pack_scenes(self) -> [int]:
#         blob = []
#         for scene_name in self.scenetab:
#             scene = self.scenetab[scene_name]
#             for item in scene[self.val_idx]:
#                 # print(f"item {item}")
#                 end_words = ['end', 'all', 'last']
#                 if len(item) == 2 and item[0] == 'skip':
#                     val = int(item[1].split()[0])
#                     if 0 <= val <= MAX_SKIP_VAL:
#                         print(f"Handle skip {val}")
#                         v = pack_four(FLAG_SKIP, val, 0, 0)
#                         blob.extend([v])
#                     else:
#                         print(f"*** Skipval({val}) must be >=0 and <={MAX_SKIP_VAL}.")
#                 elif item in end_words:
#                     x = 255 - end_words.index(item)
#                     v = pack_four(x, 0, 0, 0)
#                     blob.extend([v])
#                 else:
#                     if len(item) >= 3:
#                         f = 0 if len(item) == 3 else int(item[3])
#                         if f < 0 or f > 250:
#                             print(f"*** pack: bad multiplier (must be 0->250) {f} in {scene_name}, bad {item}")
#                             return None
#                         else:
#                             v = pack_four(f, int(item[0] * 255), int(item[1] * 255), int(item[2] * 255))
#                             blob.extend([v])
#                     else:
#                         print(f"*** pack: {scene_name}, bad {item}")
#                         return None
#         # print(f"scene_blob: {blob}")
#         return blob


# def parse_int(_, arg="") -> int:
#     if only_int_digits(arg):
#         return int(arg)
#     # print(f"parse_int: arg = {arg}")
#     return 1 << 33
#
#
# def parse_signed(_, arg="") -> int:
#     if only_signed_digits(arg):
#         return int(arg)
#     # print(f"parse_signed: arg = {arg}")
#     return 4 << 33
#
#
# def parse_time(_, arg="") -> int:
#     if only_float_digits(arg):
#         f = float(arg)
#         return int(f * 1000.0)
#     # print(f"parse_time: arg = {arg}")
#     return 2 << 33
#
#
# def parse_code_pointer(context, arg="") -> int:
#     # print(f"parse_code_pointer: {arg}")
#     ref = context.symtab.ref(arg, context.pos())
#     # print(f"parse_code_pointer: arg = {arg} val = {ref}")
#     return ref
#
#
# def parse_scene_pointer(context, arg="") -> int:
#     if only_int_digits(arg):
#         return int(arg)
#     # print(f"parse_scene_pointer: scene_name = {arg}")
#     if arg in context.scenetab.scenetab:
#         scene = context.scenetab.scenetab[arg]
#         return scene[SceneTable.idx_idx]
#     else:
#         print(f"*** Unknown scene name '{arg}'")
#     return 3 << 33
#
#
# # ################################################################
#
#
# def print_int(arg):
#     # print(f"parse_int: arg = {arg} ", end='')
#     return f"{arg}"
#
#
# print_code_pointer = print_int
# print_scene_pointer = print_int
#
#
# def print_signed(arg):
#     return ('+' if arg > 0 else '') + print_int(arg)
#
#
# def print_time(arg):
#     # print(f"parse_time: arg = {arg} ", end='')
#     return str(arg / 1000.0)
#
# # ################################################################
#
#
# class Cmd:
#     end = 0     # end                       -- stop running.
#     upda = 1    # upda                      -- update leds that need updating.
#     yiel = 2    # yiel                      -- wait until next tick.
#     wait = 3    # wait (n)                  -- wait for (n) seconds.
#     jump = 4    # jump (n)                  -- jump to a new line in routine.
#     call = 5    # call (n)                  -- call a sub routine.
#     repe = 6    # repe (n)                  -- repeat the next line (n) times.
#     sphy = 7    # sphy (s)                  -- set current led string (1->8 is physical string), 0 is current, <1 all.
#     scen = 8    # scen (n)                  -- paint scene (n).
#     rend = 9    # scen (n)                  -- paint scene (n), no update.
#     shif = 10    # shif (+/-n)               -- shift led color values (values that are shifted off the end are lost).
#     rota = 11    # rota (+/-n)               -- rotate led value. (end wraps).
#     morp = 12    # morp (t) [scene] (n)      -- morph current scene into new scene (n) over (t) seconds.
#     intr = 13   # intr (n)                  -- interrupt current routine.
#     queu = 14   # queu (n)                  -- add routine to queue.
#     trig = 15   # trig (n) [routine] (n)    -- bind a trigger to a routine.
#     phys = 16   # phys (s) (n)              -- command to set number of leds for a specific phy.
#
#     arg1_immediate = (1 << 16)
#     arg1_symbol = (2 << 16)
#     arg1_variable = (3 << 16)
#     arg1_control = (4 << 16)
#
#     arg2_immediate = (1 << 20)
#     arg2_symbol = (2 << 20)
#     arg2_variable = (3 << 20)
#     arg2_control = (4 << 20)
#
#     cmd = {'intr': intr, 'queu': queu, 'call': call, 'jump': jump, 'repe': repe,
#            'wait': wait, 'yiel': yiel, 'upda': upda, 'sphy': sphy, 'scen': scen,
#            'rend': rend, 'morp': morp, 'shif': shif, 'rota': rota, 'trig': trig,
#            'phys': phys, 'end': end}
#
#     cmdidx = {intr: 'intr', queu: 'queu', call: 'call', jump: 'jump', repe: 'repe',
#               wait: 'wait', yiel: 'yiel', upda: 'upda', sphy: 'sphy', scen: 'scen',
#               rend: 'rend', morp: 'morp', shif: 'shif', rota: 'rota', trig: 'trig',
#               phys: 'phys', end: 'end'}
#
#     parser_idx = 0
#     printer_idx = 1
#
#     args = {'intr': [[parse_code_pointer], [print_code_pointer]],
#             'upda': [[], []],
#             'queu': [[parse_code_pointer], [print_code_pointer]],
#             'call': [[parse_code_pointer], [print_code_pointer]],
#             'jump': [[parse_code_pointer], [print_code_pointer]],
#             'repe': [[parse_int, parse_code_pointer], [print_int, print_code_pointer]],
#             'wait': [[parse_time], [print_time]],
#             'yiel': [[], []],
#             'sphy': [[parse_int], [print_int]],
#             'scen': [[parse_scene_pointer], [print_scene_pointer]],
#             'rend': [[parse_scene_pointer], [print_scene_pointer]],
#             'morp': [[parse_time, parse_scene_pointer], [print_time, print_scene_pointer]],
#             'shif': [[parse_signed], [print_signed]],
#             'rota': [[parse_signed], [print_signed]],
#             'trig': [[parse_int, parse_code_pointer], [print_int, print_code_pointer]],
#             'phys': [[parse_int, parse_int], [print_int, print_int]],
#             'end': [[],[]]}
#
#
# def parser(name):
#     return Cmd.cmd[name], Cmd.args[name][Cmd.parser_idx]
#
#
# def printer(name):
#     return Cmd.args[name][Cmd.printer_idx]
#
#
# class Context:
#     def __init__(self):
#         self.filename = ""  # name of current file.
#         self.line_count = 0  # line counter for blob files.
#         self.symtab = SymbolTable()  # symbol table for programs.
#         self.scenetab = SceneTable()  # scenes
#         self.triggers = {}  # trigger table.
#         self.parser = None  # current parser.
#
#     def pos(self) -> str:
#         return f"line {self.line_count} in file '{self.filename}'"
#
#     def save(self) -> (int, str):
#         return self.line_count, self.filename
#
#     def restore(self, sav):
#         line, file = sav
#         self.line_count = line
#         self.filename = file
#
#
# def add_scene(context, scene_name):
#     return context.scenetab.add(scene_name, context.pos())
#
#
# def add_trigger(context: Context, args):
#     # print(f"add_trigger: {args}")
#     trigger_id = args[1][0]
#     trigger_prog = args[2][0]
#     if trigger_id in context.triggers:
#         print(f"*** trigger[{trigger_id}] has already been defined.")
#     else:
#         if trigger_prog & SymbolTable.unresolved_flag:
#             print(f"*** trigger[{trigger_id}] program is unresolved.")
#         else:
#             context.triggers[trigger_id] = trigger_prog
#
#
# def pack_triggers(context: Context):
#     trigger_blob = []
#     for trigger_id in context.triggers:
#         trigger = context.triggers[trigger_id]
#         print(f"pack_triggers: trig[{trigger_id}] = {trigger}")
#         trigger_blob.extend([trigger_id, trigger])
#     trigger_blob.extend([0, 0])
#     return trigger_blob
#
#
# def parse_scene(context, spl):
#     def end_parse_scene():
#         v = ' '.join(spl[1:])
#         # print(f"end_parse_scene: {v}")
#         if spl[0] == 'skip':
#             context.scenetab.extend(['skip', v])
#         elif spl[0] == 'end':
#             if not v:
#                 v = 'end'
#             context.scenetab.extend(v)
#             context.parser = None
#
#     # print("parse_scene:")
#     if spl[0] in ['end', 'skip']:
#         end_parse_scene()
#     elif spl[0] == ':scen':
#         end_parse_scene()
#         scene_name = ' '.join(spl[1:])
#         context.parser = parse_scene if add_scene(context, scene_name) else None
#     else:
#         scene_line = [float(x) for x in spl]
#         # print(f"scene_line: {scene_line}")
#         context.scenetab.extend(scene_line)
#
#
# def parse_command(context, split_line, blob_bytes) -> bool:
#     word = split_line[0]
#     if word[0] == ':':
#         cmd = word[1:]
#         if cmd == 'scen':
#             # print(f"start_parse_scene: {spl}")
#             scene_name = ' '.join(split_line[1:])
#             if add_scene(context, scene_name):
#                 context.parser = parse_scene
#         else:
#             print(f"*** Invalid command '{cmd}'")
#             return False
#     else:
#         bidx = 0
#         if word[-1:] == ':':
#             symbol_name = word[:-1]
#             # print(f"symbol: '{symbol_name}'")
#             if not context.symtab.add(symbol_name, len(blob_bytes) + 1, context.pos()):
#                 print(f"*** Can't add symbol '{symbol_name}'")
#                 return False
#             bidx += 1
#
#         if len(split_line) > bidx:
#             name = split_line[bidx]
#             if name in Cmd.cmd:
#                 cmd, args = parser(name)
#                 new = [cmd]
#                 for arg in args:
#                     bidx += 1
#                     if arg == parse_scene_pointer:
#                         args = split_line[bidx:]
#                         if len(args) == 1:
#                             args = args[0]
#                         else:
#                             args = ' '.join(args)
#                     else:
#                         args = split_line[bidx]
#                     new.append([arg(context, args)])
#                 # print(f"here: {name}")
#                 if name == 'trig':
#                     add_trigger(context, new)
#                 # elif name == 'leds':
#                 #     context.num_leds = int(args)
#                 #     print(f"Num_Leds = {context.num_leds}")
#                 else:
#                     blob_bytes.extend(flatten(new))
#             else:
#                 print(f"*** bad command {context.pos()}: '{name}'")
#                 return False
#     return True
#
#
# def read_scene_file(context: Context, filename: str):
#     """
#     read a scene library file
#     :param context: context for parsing
#     :type context: Context
#     :param filename: name of file to read
#     :type filename: str
#     :return: updated context.
#     :rtype: none
#     """
#     print(f"read_scene_file: filename = '{filename}'")
#
#     with (open(filename) as file):
#         lines = file.readlines()
#         for line in lines:
#             pass
#
#
# def read_blob_file(context: Context, filename: str) -> [bytes]:
#     """
#     read a blob file
#     :param context: context for parsing
#     :type context: Context
#     :param filename: name of file to read
#     :type filename: str
#     :return: parsed bytes
#     :rtype: bytes
#     """
#     print(f"read_blob_file: filename = '{filename}'")
#     blob_bytes = []
#     csav = context.save()
#
#     context.filename = filename
#     context.line_count = 0
#     errors = 0
#     with (open(filename) as file):
#         lines = file.readlines()
#         for line in lines:
#             context.line_count += 1
#             blob_line = strip_comments(line)
#             if blob_line:
#                 split_line = blob_line.split()
#                 if context.parser:
#                     context.parser(context, split_line)
#                 else:
#                     word = split_line[0]
#                     if word == 'include':
#                         new_bytes = read_blob_file(context, blob_filename(split_line[1]))    # recurse here!
#                         if new_bytes:
#                             blob_bytes = blob_bytes + new_bytes
#                         # else:
#                         #     print("read_blob_file: NO NEW BYTES")
#                     elif word == 'include':
#                         read_scene_file(context, blob_filename(split_line[1]))
#                     else:
#                         if not parse_command(context, split_line, blob_bytes):
#                             errors += 1
#
#     context.restore(csav)
#
#     if errors:
#         print(f"read_blob_file: errors found.")
#         return None
#
#     return blob_bytes
#
#
# def fix_forwards(context: Context, blob_ints) -> [int]:
#     new_blob = []
#     for b in blob_ints:
#         if b & SymbolTable.unresolved_flag:
#             new_val_idx = b & ~SymbolTable.unresolved_flag
#             new_val = context.symtab.idx_sym(new_val_idx)
#             if new_val != 0:
#                 b = new_val
#         new_blob.extend([b])
#     return new_blob
#
#
# def disassemble(ctx, blob_ints):
#     print("disassemble:\n---- Start.")
#     idx = 0
#     for _ in range(0, len(blob_ints)-1):
#         sym_name = ctx.symtab.match_value(idx + 1)
#         if sym_name:
#             print(f"\n{sym_name}:")
#         print(f"{idx + 1}:\t{blob_ints[idx]}", end="\t")
#         if blob_ints[idx] in Cmd.cmdidx:
#             name = Cmd.cmdidx[blob_ints[idx]]
#             idx += 1
#             print(f"{name}", end='\t')
#             args = printer(name)
#             for arg in args:
#                 print(arg(blob_ints[idx]), end=' ')
#                 idx += 1
#                 if idx >= len(blob_ints):
#                     break
#         if idx >= len(blob_ints):
#             break
#         print()
#     print("\n---- Done.\n")
#
#
# HEAD_START = 8   # First uint32_t past
#
#
# def do_compile(ctx: Context, blob_name: str) -> []:
#     def blob_bytes():
#         return flatten([bytes(final_blob[0], 'utf-8'),
#                         bytes(final_blob[1], 'utf-8')] + [to_bytes([x]) for x in final_blob[2:]])
#
#     def build_blob():
#         """
#         Take all the pieces and put them together.
#         :return: blob int list
#         :rtype: [int]
#         """
#
#         def checksum() -> [int]:
#             check = 0
#             for b in to_bytes(blob_body):
#                 check += int(b)
#             # print(f"checksum is {check}")
#             return [pack_int(check)]
#
#         blob_head = [trig_start, trig_size,
#                      prog_start, prog_size,
#                      scene_index_start, scene_count,
#                      scene_array_start, scene_array_size]
#
# #         print(f"head len is {len(blob_head) * 4}")
# #         print(f"\n{trig_start=}, {trig_size=},\n\
# # {prog_start=}, {prog_size=},\n\
# # {scene_index_start=}, {scene_count=},\n\
# # {scene_array_start=}, {scene_array_size=}")
#
#         blob_body = blob_head + trig_blob + program_blob + scene_index + scene_array
#         blob_front = ['BLOB', __version__, 0, len(blob_body)] + blob_body + checksum()
#
#         print(f"program__blob: {program_blob}")
#         disassemble(ctx, program_blob)
#         return blob_front
#
#     program_blob = read_blob_file(ctx, blob_filename(blob_name))
#
#     if ctx.symtab.unresolved():
#         return None  # return nothing if there are unresolved labels
#
#     if program_blob:
#         # disassemble(ctx, program_blob)
#         program_blob = fix_forwards(ctx, program_blob)
#         prog_size = len(program_blob)
#
#         # disassemble(program_blob)
#
#         scene_index = ctx.scenetab.pack_index()
#         scene_array = ctx.scenetab.pack_scenes()
#
#         if scene_array:
#             scene_count = len(ctx.scenetab.scenetab)
#             print(f"{scene_count} scenes.")
#
#             trig_blob = pack_triggers(ctx)
#             trig_size = len(trig_blob)
#
#             trig_start = HEAD_START
#             prog_start = trig_start + trig_size
#             scene_index_start = prog_start + prog_size
#             scene_array_start = scene_index_start + scene_count
#             scene_array_size = len(scene_array)
#
#             final_blob = build_blob()
#             return blob_bytes()
#     else:
#         print(f"do_compile: No Program Blob")
#
#
# def make_blob(blob_name: str, force=False) -> bool:
#     """
#     build a bbin for for a blob if needed.
#     :param blob_name: base name for blob
#     :type blob_name: str
#     :param force: force a build. (default: False)
#     :type force: bool
#     :return: bbin file is ready
#     :rtype: bool
#     """
#     infile_name = blob_filename(blob_name)
#     outfile_name = binb_filename(blob_name)
#
#     blob_time = path.getmtime(infile_name) if path.exists(infile_name) else ''
#     if blob_time:
#         outfile_time = path.getmtime(outfile_name) if path.exists(outfile_name) else ''
#         if not outfile_time or force or blob_time > outfile_time:
#             if not outfile_time:
#                 print(f"make_blob: first time making '{outfile_name}'")
#
#             print(f"make_blob: '{blob_name}'")
#             root_context = Context()
#
#             blob = do_compile(root_context, blob_name)
#             if blob:
#                 # print(f"Final Blob: {blob}")
#
#                 with (open(outfile_name, 'wb') as file):
#                     file.write(bytes(blob))
#             else:
#                 print("make_blob: COMPILE FAILED.")
#                 return False
#         else:
#             print(f"make_blob: '{blob_name}' is up to date")
#     else:
#         print(f"make_blob: blob '{blob_name}' does not exist.")
#         return False
#     return True
#
#
# def get_blob_file(blob_name: str):
#     with (open(binb_filename(blob_name), 'rb') as file):
#         return file.read()
#
#
__all__ = [SymbolTable]
#
#
# if __name__ == '__main__':
#     print("\n\nStart:..")
#     # make_blob('test', True)
#     make_blob('test', True)

# EndFile: buildblob.py
