""" File: scene_reader - read a file into a scene library """
__author__ = "Steven A. McClain"
__version__ = "0.1a"

# from os import path

from blobcomp.blobfiles import blib_filename
from blobcomp.context import Context
from blobcomp.parserutils import strip_comments, pack_four, only_int_digits
from blobcomp.strindx import StrindX, unpack_strindx_string


FLAG_SKIP = 0xFC
MAX_SKIP_VAL = 250


def parse_scene_pointer(context: Context, arg_types: [int], arg="") -> int:
    arg_types.append(' ')
    output = context.output
    if only_int_digits(arg):
        return int(arg)
    # print(f"parse_scene_pointer: scene_name = {arg}")
    scenetab = context.scenetab.scenetab
    if arg in scenetab:
        scene = scenetab[arg]
        return scene[SceneTable.idx_idx]
    else:
        for lib in context.scenelib:
            if arg in lib.scenetab:
                scene = lib.scenetab[arg]
                pos = scene[SceneTable.pos_idx]
                val = scene[SceneTable.val_idx]
                if context.scenetab.add(output, arg, pos):
                    for item in val:
                        context.scenetab.extend_last_added(item)
                    scene = scenetab[arg]
                    return scene[SceneTable.idx_idx]

    context.error(f"*** Unknown scene name '{arg}'")
    return 3 << 33


def print_scene_pointer(ctx: Context, arg):
    scene_table = ctx.scenetab
    strindx = ctx.strindx
    if 0 < arg <= int(len(scene_table) / 2):
        sc = scene_table[(arg - 1) * 2]
        st = unpack_strindx_string(strindx, sc)
        result = f"{arg} '{st}'"
    else:
        result = f"{arg} '<bad scene>'"
    return result


class SceneTable:
    idx_idx = 0
    val_idx = 1
    pos_idx = 2

    def __init__(self):
        self.idx = 1      # index number of next scene to be defined.
        self.scenetab = {}
        self.last_added = None

    def add(self, context: Context, name: str, pos: str) -> bool:
        """
        add a new scene (with name and position).
        :param context: items used while parsing
        :type context: Context
        :param name: name of new scene
        :type name: str
        :param pos: position in file.
        :type pos: str
        :return: True if a new scene, False if scene already exists.
        :rtype: bool
        """
        if name in self.scenetab:
            spos = self.scenetab[name][self.pos_idx]
            context.error(f"*** Scene '{name}' is already defined here '{spos}'.")
            return False
        else:
            self.scenetab[name] = [self.idx, [], pos]
            self.idx += 1
            self.last_added = name
            return True

    def extend_last_added(self, to_add):
        if self.last_added:
            rec = self.scenetab[self.last_added]
            rec[self.val_idx].extend([to_add])

    def pack_index(self, context: Context) -> [int]:
        strindx = context.strindx
        blob = []
        scene_len = 1
        for scene_name in self.scenetab:
            scene = self.scenetab[scene_name]
            stdx = strindx.add(scene_name)
            # print(f"scene '{scene_name}' starts at {scene_len}")
            blob.extend([stdx, scene_len])
            scene_len += len(scene[self.val_idx])
        # print(f"scene_index: {blob}")
        return blob

    def pack_scenes(self, ctx: Context) -> [int]:
        blob = []
        for scene_name in self.scenetab:
            scene = self.scenetab[scene_name]
            for item in scene[self.val_idx]:
                # print(f"item {item}")
                end_words = ['end', 'all', 'last']
                if len(item) == 2 and item[0] == 'skip':
                    val = int(item[1].split()[0])
                    if 0 <= val <= MAX_SKIP_VAL:
                        # output(f"Handle skip {val}")
                        v = pack_four(FLAG_SKIP, val, 0, 0)
                        blob.append(v)
                    else:
                        ctx.error(f"*** Skip val({val}) must be >=0 and <={MAX_SKIP_VAL}.")
                elif item in end_words:
                    x = 255 - end_words.index(item)
                    v = pack_four(x, 0, 0, 0)
                    blob.append(v)
                else:
                    if len(item) >= 3:
                        f = 0 if len(item) == 3 else int(item[3])
                        if f < 0 or f > 250:
                            ctx.error(f"*** pack: bad multiplier (must be 0->250) {f} in {scene_name}, bad {item}")
                            return None
                        else:
                            v = pack_four(f, int(item[0] * 255), int(item[1] * 255), int(item[2] * 255))
                            blob.append(v)
                    else:
                        ctx.error(f"*** pack: {scene_name}, bad {item}")
                        return None
        # print(f"scene_blob: {blob}")
        return blob


def add_scene(context, scene_name):
    return context.scenetab.add(context.output, scene_name, context.pos())


def parse_scene(context, spl) -> bool:
    ext_last = context.scenetab.extend_last_added
    result = True
    # print("parse_scene:")
    # if spl[0] in ['end', 'skip']:
    v = ' '.join(spl[1:])
    if not v:
        ext_last('end')
        context.parser = None
    elif spl[0] == 'skip':
        ext_last(['skip', v])
    elif spl[0] == 'end':
        ext_last(v if v in ['all', 'last'] else 'end')
        context.parser = None
    elif spl[0] == ':scen':
        ext_last('end')
        result = False
        # scene_name = ' '.join(spl[1:])
        # context.parser = parse_scene if add_scene(context, scene_name) else None
    else:
        scene_line = [float(x) for x in spl]
        # print(f"scene_line: {scene_line}")
        ext_last(scene_line)
    return result


# def start_parse_scene(context, scene_name):
#     if add_scene(context, scene_name):
#         context.parser = parse_scene


def read_scene_file(ctx: Context, filename: str) -> SceneTable:
    """
    read a scene library file
    :param ctx: context for parsing.
    :type ctx: Context
    :param filename: name of file to read
    :type filename: str
    :return: scene table
    :rtype: SceneTable
    """

    filename = blib_filename(filename)

    output = ctx.output
    output(f"read_scene_file: filename = '{filename}'")

    with (open(filename) as file):
        old_filename = ctx.filename
        old_line_count = ctx.line_count
        ctx.filename = filename
        ctx.line_count = 0

        lines = file.readlines()
        for line in lines:
            ctx.line_count += 1
            blob_line = strip_comments(line)
            if blob_line:
                split_line = blob_line.split()
                word = split_line[0]
                if word[0] == ':':
                    cmd = word[1:]
                    if cmd == 'scen':
                        if ctx.parser == parse_scene:
                            ctx.scenetab.extend_last_added('end')   # add missing end.

                        # print(f"start_parse_scene: {spl}")
                        scene_name = ' '.join(split_line[1:])
                        if add_scene(ctx, scene_name):
                            # print(f"add scene {scene_name}")
                            ctx.parser = parse_scene
                        else:
                            ctx.error(f"*** read_scene_file: can't add scene {scene_name}")
                    else:
                        ctx.error(f"*** read_scene_file: bad command {cmd}")
                elif word == 'scenes':
                    read_scene_file(ctx, split_line[1])
                elif ctx.parser:
                    ctx.parser(ctx, split_line)
                else:
                    ctx.error(f"read_scene_file: skipping {filename}:{ctx.line_count}")
    ctx.filename = old_filename
    ctx.line_count = old_line_count

    return ctx.scenetab


def read_scene_lib(output, libname) -> SceneTable:
    context = Context()
    context.output = output
    context.scenetab = SceneTable()
    context.parser = parse_scene
    context.strindx = StrindX()
    return read_scene_file(context, libname)


__all__ = [parse_scene_pointer, print_scene_pointer,
           SceneTable,
           add_scene,
           read_scene_lib]

# EndFile: scene_reader.py
