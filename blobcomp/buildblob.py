""" File: build_blob - turn blob text file into binary blob file """
__author__ = "Steven A. McClain"
__version__ = "0.2d"  # This is the version that is stored in the blob file.
# __version__ Must only be 4 characters long.


from os import path

from blobcomp.blobfiles import blob_filename, binb_filename
from blobcomp.context import Context
from blobcomp.command import Cmd, parser
from blobcomp.scenereader import (SceneTable, read_scene_lib, add_scene, parse_scene, parse_scene_pointer)
from blobcomp.strindx import StrindX
from blobcomp.symboltable import SymbolTable
from blobcomp.parserutils import flatten, to_bytes, pack_int, strip_comments, parse_int, parse_code_pointer
from blobcomp.varstab import VarsTab
from blobcomp.vstrings import VString, add_vstr, parse_vstr


HEADER_SIZE = 21   # First uint32_t past header


# # ################################################################


def add_trigger(context: Context, trigger_id, trigger_prog):
    # output(f"add_trigger: {args}")
    if trigger_id in context.triggers:
        context.error(f"*** trigger[{trigger_id}] has already been defined.")
    else:
        if trigger_prog & SymbolTable.unresolved_flag:
            context.error(f"*** trigger[{trigger_id}] program is unresolved.")
        else:
            context.triggers[trigger_id] = trigger_prog


def pack_triggers(context: Context):
    # print(f"pack_triggers:")
    trigger_blob = []
    for trigger_id, trigger in context.triggers.items():
        # print(f"  trig[{trigger_id}] = {trigger}")
        trigger_blob.extend([trigger_id, trigger])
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
        elif cmd == 'vstr':
            # print(f"start_parse_scene: {spl}")
            vstr_name = ' '.join(split_line[1:])
            if add_vstr(context, vstr_name):
                context.parser = parse_vstr
        elif cmd == 'trig':
            # print(f"add trigger: {split_line}")
            if len(split_line) >= 3:
                trig_num = parse_int(context, [], split_line[1])
                trig_prog = parse_code_pointer(context, [], split_line[2])
                add_trigger(context, trig_num, trig_prog)
        elif cmd == 'phys':
            # print(f"set phys: {split_line}")
            num_phy = len(split_line) - 1
            phys = [num_phy]
            if num_phy > 0:
                for item in split_line[1:]:
                    num = parse_int(context, [], item)
                    phys.append(num)
                print(f"PHYS: {phys}")
                context.phystrs.extend(phys)
        elif cmd == 'vari' or cmd == 'glob':
            # print(f"start_parse_scene: {spl}")
            # variable_name = ' '.join(split_line[1:])
            is_local = cmd == 'vari'
            if len(split_line) >= 2:
                variable_name = split_line[1]
                if not context.varstab.find(variable_name):
                    if len(split_line) >= 3:
                        s = split_line[2]
                        if '.' in s:
                            val = float(s)
                            context.varstab.add(variable_name, is_local, 'float', val)
                        else:
                            val = int(s)
                            if any(x in s for x in ['+', '-']):
                                context.varstab.add(variable_name, is_local, 'int', val)
                            else:
                                context.varstab.add(variable_name, is_local, 'uint', val)
                    else:
                        context.varstab.add(variable_name, is_local, 'uint', 0)
                else:
                    context.error(f"*** :vari - duplicate variable name {{{variable_name}}}.")
            else:
                context.error("*** :vari - expecting variable name.")
        else:
            context.error(f"*** Invalid directive '{cmd}'")
            return False
    else:
        bidx = 0
        if word[-1:] == ':':
            symbol_name = word[:-1]
            # print(f"symbol: '{symbol_name}'")
            if not context.symtab.add(context, symbol_name, len(blob_bytes) + 1, context.pos()):
                context.error(f"*** Can't add symbol '{symbol_name}'")
                return False
            bidx += 1

        if len(split_line) > bidx:
            name = split_line[bidx]
            if name in Cmd.cmd:
                cmd, args = parser(name)
                new = [cmd]
                arg_type = []
                cmd_flags = 0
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
                    new.append([arg(context, arg_type, args)])
                    if len(arg_type) >= 1:
                        if arg_type[0] == 'V':
                            cmd_flags |= Cmd.arg1_is_variable
                    if len(arg_type) >= 2:
                        if arg_type[1] == 'V':
                            cmd_flags |= Cmd.arg2_is_variable
                if cmd_flags:
                    new[0] = new[0] | cmd_flags

                blob_bytes.extend(flatten(new))
            else:
                context.error(f"*** bad command {context.pos()}: '{name}'")
                return False
    return True


def read_scene_file(context, filename):
    simlib = read_scene_lib(context.output, filename)
    context.scenelib += [simlib]


def parse_blob_file(context: Context, filename: str) -> [bytes]:
    """
    parse a blob file
    :param context: context for parsing
    :type context: Context
    :param filename: name of file to read
    :type filename: str
    :return: parsed
    :rtype: bytes
    """
    output = context.output
    output(f"parse_blob_file: filename = '{filename}'")
    blob_bytes = []
    ctx_save = context.save()

    context.filename = filename
    context.line_count = 0
    try:
        errors = 0
        with (open(filename) as file):
            lines = file.readlines()
            for line in lines:
                context.line_count += 1
                blob_line = strip_comments(line)
                if blob_line:
                    split_line = blob_line.split()
                    got_one = False
                    if context.parser:
                        got_one = context.parser(context, split_line)

                    if not got_one:
                        word = split_line[0]
                        if word == 'include':
                            new_bytes = parse_blob_file(context, blob_filename(split_line[1]))    # recurse here!
                            if new_bytes:
                                blob_bytes = blob_bytes + new_bytes
                        elif word == 'scenes':
                            read_scene_file(context, split_line[1])
                        else:
                            if not parse_command(context, split_line, blob_bytes):
                                errors += 1

        context.restore(ctx_save)

        if errors:
            return None

    except FileNotFoundError:
        context.error(f"*** Can't open '{filename}'.")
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
        new_blob.append(b)
    return new_blob


def do_compile(ctx: Context, blob_name: str) -> []:
    def blob_bytes():
        return flatten([bytes(final_blob[0], 'utf-8'),
                        bytes(final_blob[1], 'utf-8')] + [to_bytes([x]) for x in final_blob[2:]])

    def build_blob() -> [int]:
        """
        Take all the pieces and put them together.
        :return: blob int list
        :rtype: [int]
        """

        def checksum() -> [int]:
            chk = 0
            for b in to_bytes(blob_body):
                chk += int(b)
            # print(f"checksum is {check}")
            return pack_int(chk)

        blob_head = [name_stdx,
                     phys_start, phys_size,
                     strindx_start, strindx_size,
                     varstab_start, varstab_size,
                     symtab_start, symtab_size,
                     vstring_index_start, vstring_index_size,
                     vstring_array_start, vstring_array_size,
                     scene_index_start, scene_index_size,
                     scene_array_start, scene_array_size,
                     trig_start, trig_size,
                     prog_start, prog_size,
                     ]

        blob_body = (blob_head + phys_blob + strindx + varstab_blob + symtab + vstring_index + vstring_array +
                     scene_index + scene_array + trig_blob + program_blob)
        check = checksum()
        blob_front = ['BLOB', __version__, len(blob_body), check] + blob_body

        return blob_front

    program_blob = parse_blob_file(ctx, blob_filename(blob_name))

    if ctx.error_count == 0:
        if ctx.symtab.unresolved(ctx.output):
            return None  # return nothing if there are unresolved labels

        if program_blob:
            program_blob = fix_forwards(ctx, program_blob)
            prog_size = len(program_blob)

            phys_blob = ctx.phystrs
            phys_size = len(phys_blob)

            name_stdx = ctx.strindx.add(blob_name)

            varstab_blob = ctx.varstab.pack(ctx)
            varstab_size = len(varstab_blob)

            symtab = ctx.symtab.pack(ctx)
            symtab_size = len(symtab)

            vstring_index = ctx.vstring.pack_index()
            vstring_index_size = len(vstring_index)
            vstring_array = ctx.vstring.pack_array()
            vstring_array_size = len(vstring_array)

            scene_index = ctx.scenetab.pack_index(ctx)
            scene_index_size = len(scene_index)
            scene_array = ctx.scenetab.pack_scenes(ctx)
            scene_array_size = len(scene_array)

            trig_blob = pack_triggers(ctx)
            trig_size = len(trig_blob)

            strindx = ctx.strindx.pack()
            strindx_size = len(strindx)

            phys_start = HEADER_SIZE
            strindx_start = phys_start + phys_size
            varstab_start = strindx_start + strindx_size
            symtab_start = varstab_start + varstab_size
            vstring_index_start = symtab_start + symtab_size
            vstring_array_start = vstring_index_start + vstring_index_size
            scene_index_start = vstring_array_start + vstring_array_size
            scene_array_start = scene_index_start + scene_index_size
            trig_start = scene_array_start + scene_array_size
            prog_start = trig_start + trig_size

            final_blob = build_blob()
            return blob_bytes()
        else:
            ctx.output(f"do_compile: No Program Blob")


def make_blob(output, blob_name: str, force=False) -> bool:
    """
    build a blob_bin for a blob if needed.
    :param output: function for writing messages.
    :type output: function that takes a string
    :param blob_name: base name for blob
    :type blob_name: str
    :param force: force a build. (default: False)
    :type force: bool
    :return: blob_bin file is ready
    :rtype: bool
    """
    infile_name = blob_filename(blob_name)
    outfile_name = binb_filename(blob_name)

    blob_time = path.getmtime(infile_name) if path.exists(infile_name) else ''
    if blob_time:
        outfile_time = path.getmtime(outfile_name) if path.exists(outfile_name) else ''
        if (not outfile_time) or force or (blob_time > outfile_time):
            if not outfile_time:
                output(f"make_blob: first time making '{outfile_name}'")

            output(f"make_blob: '{blob_name}'")
            root_context = Context()
            root_context.output = output
            root_context.varstab = VarsTab()
            root_context.vstring = VString()
            root_context.symtab = SymbolTable()  # symbol table for programs.
            root_context.scenetab = SceneTable()  # scenes
            root_context.strindx = StrindX()

            blob = do_compile(root_context, blob_name)
            errs = root_context.error_count
            if errs:
                output(f"*** Compile FAILED!!!  {errs} error{'s' if errs > 1 else ''}")
                return False
            elif blob:
                # output(f"Final Blob: len = {len(blob)}")
                with (open(outfile_name, 'wb') as file):
                    file.write(bytes(blob))
            else:
                output("*** make_blob: COMPILE FAILED.")
                return False
        else:
            output(f"make_blob: '{blob_name}' is up to date.")
    else:
        output(f"*** make_blob: blob '{blob_name}' does not exist.")
        return False
    return True


def get_blob_file(blob_name: str):
    with (open(binb_filename(blob_name), 'rb') as file):
        return file.read()


__all__ = [make_blob]


# EndFile: build_blob.py
