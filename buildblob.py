""" blob builder - turn blob text file into binary blob file """
__author__ = "Steven A. McClain"
__version__ = "0.2a"
# __version__ Must only be 4 characters long.


from os import path

from blobfiles import blob_filename, binb_filename
from context import Context
from strindx import StrindX
from scenereader import (SceneTable, read_scene_lib, add_scene, parse_scene,
                         print_scene_pointer, parse_scene_pointer)

from symboltable import SymbolTable
from parseruitls import (parse_int, print_int,
                         parse_signed, print_signed,
                         parse_time, print_time,
                         parse_code_pointer, print_code_pointer,
                         flatten, to_bytes, pack_int, strip_comments)
from vstrings import VString

# # ################################################################


class Cmd:
    end = 0     # end                       -- stop running.
    upda = 1    # upda                      -- update leds that need updating.
    yiel = 2    # yiel                      -- wait until next tick.
    wait = 3    # wait (n)                  -- wait for (n) seconds.
    jump = 4    # jump (n)                  -- jump to a new line in routine.
    call = 5    # call (n)                  -- call a sub routine.
    repe = 6    # repe (n)                  -- repeat the next line (n) times.
    sphy = 7    # sphy (s)                  -- set current led string (1->8 is physical string), 0 is current, <1 all.
    scen = 8    # scen (n)                  -- paint scene (n).
    rend = 9    # scen (n)                  -- paint scene (n), no update.
    shif = 10   # shif (+/-n)               -- shift led color values (values that are shifted off the end are lost).
    rota = 11   # rota (+/-n)               -- rotate led value. (end wraps).
    morp = 12   # morp (t) [scene] (n)      -- morph current scene into new scene (n) over (t) seconds.
    intr = 13   # intr (n)                  -- interrupt current routine.
    queu = 14   # queu (n)                  -- add routine to queue.
    trig = 15   # trig (n) [routine] (n)    -- bind a trigger to a routine.
    phys = 16   # phys (s) (n)              -- command to set number of leds for a specific phy.

    arg1_immediate = (1 << 16)
    arg1_symbol = (2 << 16)
    arg1_variable = (3 << 16)
    arg1_control = (4 << 16)

    arg2_immediate = (1 << 20)
    arg2_symbol = (2 << 20)
    arg2_variable = (3 << 20)
    arg2_control = (4 << 20)

    cmd = {'intr': intr, 'queu': queu, 'call': call, 'jump': jump, 'repe': repe,
           'wait': wait, 'yiel': yiel, 'upda': upda, 'sphy': sphy, 'scen': scen,
           'rend': rend, 'morp': morp, 'shif': shif, 'rota': rota, 'trig': trig,
           'phys': phys, 'end': end}

    cmdidx = {intr: 'intr', queu: 'queu', call: 'call', jump: 'jump', repe: 'repe',
              wait: 'wait', yiel: 'yiel', upda: 'upda', sphy: 'sphy', scen: 'scen',
              rend: 'rend', morp: 'morp', shif: 'shif', rota: 'rota', trig: 'trig',
              phys: 'phys', end: 'end'}

    parser_idx = 0
    printer_idx = 1

    args = {'intr': [[parse_code_pointer], [print_code_pointer]],
            'upda': [[], []],
            'queu': [[parse_code_pointer], [print_code_pointer]],
            'call': [[parse_code_pointer], [print_code_pointer]],
            'jump': [[parse_code_pointer], [print_code_pointer]],
            'repe': [[parse_int, parse_code_pointer], [print_int, print_code_pointer]],
            'wait': [[parse_time], [print_time]],
            'yiel': [[], []],
            'sphy': [[parse_int], [print_int]],
            'scen': [[parse_scene_pointer], [print_scene_pointer]],
            'rend': [[parse_scene_pointer], [print_scene_pointer]],
            'morp': [[parse_time, parse_scene_pointer], [print_time, print_scene_pointer]],
            'shif': [[parse_signed], [print_signed]],
            'rota': [[parse_signed], [print_signed]],
            'trig': [[parse_int, parse_code_pointer], [print_int, print_code_pointer]],
            'phys': [[parse_int, parse_int], [print_int, print_int]],
            'end': [[], []]}


def parser(name):
    return Cmd.cmd[name], Cmd.args[name][Cmd.parser_idx]


def printer(name):
    return Cmd.args[name][Cmd.printer_idx]


def add_trigger(context: Context, args):
    # print(f"add_trigger: {args}")
    trigger_id = args[1][0]
    trigger_prog = args[2][0]
    if trigger_id in context.triggers:
        print(f"*** trigger[{trigger_id}] has already been defined.")
    else:
        if trigger_prog & SymbolTable.unresolved_flag:
            print(f"*** trigger[{trigger_id}] program is unresolved.")
        else:
            context.triggers[trigger_id] = trigger_prog


def pack_triggers(context: Context):
    print(f"pack_triggers:")
    trigger_blob = []
    for trigger_id in context.triggers:
        trigger = context.triggers[trigger_id]
        print(f"  trig[{trigger_id}] = {trigger}")
        trigger_blob.extend([trigger_id, trigger])
    trigger_blob.extend([0, 0])
    return trigger_blob


def parse_command(context, split_line, blob_bytes) -> bool:
    word = split_line[0]
    if word[0] == ':':
        cmd = word[1:]
        if cmd == 'scen':
            # print(f"start_parse_scene: {spl}")
            scene_name = ' '.join(split_line[1:])
            if add_scene(context, scene_name):
                context.parser = parse_scene
        else:
            print(f"*** Invalid command '{cmd}'")
            return False
    else:
        bidx = 0
        if word[-1:] == ':':
            symbol_name = word[:-1]
            # print(f"symbol: '{symbol_name}'")
            if not context.symtab.add(symbol_name, len(blob_bytes) + 1, context.pos()):
                print(f"*** Can't add symbol '{symbol_name}'")
                return False
            bidx += 1

        if len(split_line) > bidx:
            name = split_line[bidx]
            if name in Cmd.cmd:
                cmd, args = parser(name)
                new = [cmd]
                for arg in args:
                    bidx += 1
                    if arg == parse_scene_pointer:
                        args = split_line[bidx:]
                        if len(args) == 1:
                            args = args[0]
                        else:
                            args = ' '.join(args)
                    else:
                        args = split_line[bidx]
                    new.append([arg(context, args)])
                # print(f"here: {name}")
                if name == 'trig':
                    add_trigger(context, new)
                # elif name == 'leds':
                #     context.num_leds = int(args)
                #     print(f"Num_Leds = {context.num_leds}")
                else:
                    blob_bytes.extend(flatten(new))
            else:
                print(f"*** bad command {context.pos()}: '{name}'")
                return False
    return True


def read_scene_file(context, filename):
    simlib = read_scene_lib(filename)
    print(simlib)
    context.scenelib += [simlib]


def read_blob_file(context: Context, filename: str) -> [bytes]:
    """
    read a blob file
    :param context: context for parsing
    :type context: Context
    :param filename: name of file to read
    :type filename: str
    :return: parsed
    :rtype: bytes
    """
    print(f"read_blob_file: filename = '{filename}'")
    blob_bytes = []
    csav = context.save()

    context.filename = filename
    context.line_count = 0
    errors = 0
    with (open(filename) as file):
        lines = file.readlines()
        for line in lines:
            context.line_count += 1
            blob_line = strip_comments(line)
            if blob_line:
                split_line = blob_line.split()
                if context.parser:
                    context.parser(context, split_line)
                else:
                    word = split_line[0]
                    if word == 'include':
                        new_bytes = read_blob_file(context, blob_filename(split_line[1]))    # recurse here!
                        if new_bytes:
                            blob_bytes = blob_bytes + new_bytes
                        # else:
                        #     print("read_blob_file: NO NEW BYTES")
                    elif word == 'scenes':
                        read_scene_file(context, split_line[1])
                    else:
                        if not parse_command(context, split_line, blob_bytes):
                            errors += 1

    context.restore(csav)

    if errors:
        print(f"read_blob_file: errors found.")
        return None

    return blob_bytes


def fix_forwards(context: Context, blob_ints) -> [int]:
    new_blob = []
    for b in blob_ints:
        if b & SymbolTable.unresolved_flag:
            new_val_idx = b & ~SymbolTable.unresolved_flag
            new_val = context.symtab.idx_sym(new_val_idx)
            if new_val != 0:
                b = new_val
        new_blob.extend([b])
    return new_blob


def disassemble(ctx, blob_ints):
    print("disassemble:\n---- Start.")
    idx = 0
    for _ in range(0, len(blob_ints)-1):
        sym_name = ctx.symtab.match_value(idx + 1)
        if sym_name:
            print(f"\n{sym_name}:")
        print(f"{idx + 1}:\t{blob_ints[idx]}", end="\t")
        if blob_ints[idx] in Cmd.cmdidx:
            name = Cmd.cmdidx[blob_ints[idx]]
            idx += 1
            print(f"{name}", end='\t')
            args = printer(name)
            for arg in args:
                print(arg(blob_ints[idx]), end=' ')
                idx += 1
                if idx >= len(blob_ints):
                    break
        if idx >= len(blob_ints):
            break
        print()
    print("\n---- Done.\n")


HEAD_START = 8   # First uint32_t past


def do_compile(ctx: Context, blob_name: str) -> []:
    def blob_bytes():
        return flatten([bytes(final_blob[0], 'utf-8'),
                        bytes(final_blob[1], 'utf-8')] + [to_bytes([x]) for x in final_blob[2:]])

    def build_blob():
        """
        Take all the pieces and put them together.
        :return: blob int list
        :rtype: [int]
        """

        def checksum() -> [int]:
            check = 0
            for b in to_bytes(blob_body):
                check += int(b)
            # print(f"checksum is {check}")
            return [pack_int(check)]

        blob_head = [trig_start, trig_size,
                     vstring_index_start, vstring_index_size,
                     vstring_array_start, vstring_array_size,
                     prog_start, prog_size,
                     scene_index_start, scene_count,
                     scene_array_start, scene_array_size,
                     symtab_start, symtab_size,
                     strindx_start, strindx_size]

#         print(f"head len is {len(blob_head) * 4}")
#         print(f"\n{trig_start=}, {trig_size=},\n\
# {prog_start=}, {prog_size=},\n\
# {scene_index_start=}, {scene_count=},\n\
# {scene_array_start=}, {scene_array_size=}")

        blob_body = (blob_head + trig_blob + vstring_index + vstring_array +
                     program_blob + scene_index + scene_array +
                     symtab + strindx)
        blob_front = ['BLOB', __version__, 0, len(blob_body)] + blob_body + checksum()

        # print(f"program__blob: {program_blob}")
        # disassemble(ctx, program_blob)
        return blob_front

    program_blob = read_blob_file(ctx, blob_filename(blob_name))

    if ctx.symtab.unresolved():
        return None  # return nothing if there are unresolved labels

    if program_blob:
        program_blob = fix_forwards(ctx, program_blob)
        prog_size = len(program_blob)

        vstring_index = ctx.vstring.pack_index()
        vstring_index_size = len(vstring_index)

        vstring_array = ctx.vstring.pack_array()
        vstring_array_size = len(vstring_array)

        scene_index = ctx.scenetab.pack_index()
        scene_array = ctx.scenetab.pack_scenes()
        scene_array_size = len(scene_array)

        if scene_array:
            scene_count = len(ctx.scenetab.scenetab)
            print(f"{scene_count} scenes.")

            trig_blob = pack_triggers(ctx)
            trig_size = len(trig_blob)

            symtab = ctx.symtab.pack(ctx)
            symtab_size = len(symtab)

            strindx = ctx.strindx.pack()
            strindx_size = len(strindx)

            trig_start = HEAD_START
            prog_start = trig_start + trig_size
            vstring_index_start = prog_start + prog_size
            vstring_array_start = vstring_index_start + vstring_index_size
            scene_index_start = vstring_array_start + vstring_index_size
            scene_array_start = scene_index_start + scene_count
            symtab_start = scene_array_start + scene_array_size
            strindx_start = symtab_start + symtab_size

            final_blob = build_blob()
            return blob_bytes()
    else:
        print(f"do_compile: No Program Blob")


def make_blob(blob_name: str, force=False) -> bool:
    """
    build a bbin for for a blob if needed.
    :param blob_name: base name for blob
    :type blob_name: str
    :param force: force a build. (default: False)
    :type force: bool
    :return: bbin file is ready
    :rtype: bool
    """
    infile_name = blob_filename(blob_name)
    outfile_name = binb_filename(blob_name)

    blob_time = path.getmtime(infile_name) if path.exists(infile_name) else ''
    if blob_time:
        outfile_time = path.getmtime(outfile_name) if path.exists(outfile_name) else ''
        if not outfile_time or force or blob_time > outfile_time:
            if not outfile_time:
                print(f"make_blob: first time making '{outfile_name}'")

            print(f"make_blob: '{blob_name}'")
            root_context = Context()
            root_context.vstring = VString()
            root_context.symtab = SymbolTable()  # symbol table for programs.
            root_context.scenetab = SceneTable()  # scenes
            root_context.strindx = StrindX()

            blob = do_compile(root_context, blob_name)
            if blob:
                # print(f"Final Blob: {blob}")

                with (open(outfile_name, 'wb') as file):
                    file.write(bytes(blob))
            else:
                print("make_blob: COMPILE FAILED.")
                return False
        else:
            print(f"make_blob: '{blob_name}' is up to date")
    else:
        print(f"make_blob: blob '{blob_name}' does not exist.")
        return False
    return True


def get_blob_file(blob_name: str):
    with (open(binb_filename(blob_name), 'rb') as file):
        return file.read()


__all__ = [make_blob]


if __name__ == '__main__':
    print("\n\nStart:..")
    # make_blob('test', True)
    make_blob('test', True)

# EndFile: buildblob.py
