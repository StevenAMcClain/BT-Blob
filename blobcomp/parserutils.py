""" parser utils - various parser utilities """
__author__ = "Steven A. McClain"
__version__ = "0.1a"


from blobcomp.context import Context


def _only_(a: str, b: str) -> bool:
    """
    returns true if all characters in string are in b.
    :param a: string to check
    :type a: str
    :param b: digits list
    :type b: str
    :return: true if all are valid digits. includes '.' and '-'
    :rtype: bool
    """
    for ch in a:
        if ch not in b:
            return False
    return True


def only_int_digits(a: str) -> bool:
    return _only_(a, "0123456789")


def only_signed_digits(a: str) -> bool:
    return _only_(a, "-0123456789")


def only_float_digits(a: str) -> bool:
    return _only_(a, ".-0123456789")


def strip_comments(line):
    """
    strip the comments from a string
    :param line: input line.
    :type line: str
    :return: line with comments stripped.
    :rtype: str
    """
    idx = line.find('#')
    line = line[:idx] if idx >= 0 else line
    return line.strip()


def to_bytes(alist: [int]) -> bytes:
    def four_bytes(i):
        return (i & 0xFFFFFFFF).to_bytes(4, 'little')

    result = []
    for item in alist:
        result += four_bytes(item)

    return bytes(result)


def pack_four(a, b, c, d):
    # return (a << 24) + (b << 16) + (c << 8) + d
    return (d << 24) + (c << 16) + (b << 8) + a


def unpack_four(i: int) -> (int, int, int, int):
    a = (i & 0xFF)
    b = (i & 0xFF00) >> 8
    c = (i & 0xFF0000) >> 16
    d = (i & 0xFF000000) >> 24
    return a, b, c, d


def pack_int(i: int):
    return pack_four((i & 0xFF),
                     (i & 0xFF00) >> 8,
                     (i & 0xFF0000) >> 16,
                     (i & 0xFF000000) >> 24)
    # return pack_four((i & 0xFF000000) >> 24,
    #                  (i & 0xFF0000) >> 16,
    #                  (i & 0xFF00) >> 8,
    #                  (i & 0xFF))


def flatten(alist: []) -> []:
    """
    flatten a list of lists into a single list
    :param alist: original
    :type alist: list
    :return: new flattened
    :rtype: list
    """
    flat_list = []
    for row in alist:
        flat_list += [row] if isinstance(row, int) else row
    return flat_list

# ##############################################


def parse_int(context: Context, arg_types: [int], arg="") -> int:
    if only_int_digits(arg):
        arg_types.append(' ')
        return int(arg)
    elif arg[0] == '{':
        var_name = arg[1:-1]
        if context.varstab.find(var_name):
            arg_types.append('V')
            print(f"parse_time: is var {var_name}")
            return context.varstab.idx(var_name)
        else:
            context.error(f"*** Variable '{var_name}' is undefined.")
    # print(f"parse_int: arg = {arg}")
    return 1 << 33


def parse_signed(context: Context, arg_types: [int], arg="") -> int:
    if only_signed_digits(arg):
        arg_types.append(' ')
        return int(arg)
    elif arg[0] == '{':
        var_name = arg[1:-1]
        if context.varstab.find(var_name):
            arg_types.append('V')
            print(f"parse_time: is var {var_name}")
            return context.varstab.idx(var_name)
        else:
            context.error(f"*** Variable '{var_name}' is undefined.")
    # print(f"parse_signed: arg = {arg}")
    return 4 << 33


def parse_time(context: Context, arg_types: [int], arg="") -> int:
    if only_float_digits(arg):
        arg_types.append(' ')
        f = float(arg)
        return int(f * 1000.0)
    elif arg[0] == '{':
        var_name = arg[1:-1]
        if context.varstab.find(var_name):
            arg_types.append('V')
            print(f"parse_time: is var {{{var_name}}}")
            return context.varstab.idx(var_name)
        else:
            context.error(f"*** Variable '{var_name}' is undefined.")
    # print(f"parse_time: arg = {arg}")
    return 2 << 33


def parse_code_pointer(context, arg_types: [int], arg="") -> int:
    arg_types.append(' ')
    # print(f"parse_code_pointer: {arg}")
    ref = context.symtab.ref(context, arg, context.pos())
    # print(f"parse_code_pointer: arg = {arg} val = {ref}")
    return ref


# ################################################################


def print_int(_, arg):
    return f"{arg}"


def print_code_pointer(ctx: Context, arg):
    sym_tab = ctx.symtab
    v = sym_tab.match_value(arg)
    if v != "":
        if only_int_digits(v):
            return f"{arg} '0x{hex(int(v))}'"
        else:
            return f"{arg} '{v}'"
    else:
        return f"{arg} '<unknown>'"


def print_signed(_, arg):
    if arg > (1 << 31):
        arg = -((1 << 32) - arg)
        result = print_int(_, arg)
    else:
        result = '+' + print_int(_, arg)
    return result


def print_time(_, arg):
    return str(arg / 1000.0)


__all__ = [only_int_digits, only_signed_digits, only_float_digits, strip_comments,
           to_bytes, pack_int, pack_four, flatten,
           parse_int, print_int,
           parse_signed, print_signed,
           parse_time, print_time,
           parse_code_pointer, print_code_pointer
           ]


# EndFile: parserutils.py
