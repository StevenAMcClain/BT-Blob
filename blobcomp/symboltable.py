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

    def add(self, context: Context, name: str, value: int, pos: str) -> int:
        """
        Add a new symbol.
        :param context: context for parsing
        :type context: Context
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
                context.error(f"*** Symbol '{name}' is already defined here {spos}.")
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
        for idx_name, sym in self.syms.items():
            if idx == sym[self.idx_idx]:
                return sym[self.val_idx]
        return 0

    def match_value(self, val):
        for sym_name, sym in self.syms.items():
            if val == sym[self.val_idx]:
                return sym_name
        return ""

    def ref(self, context, name, pos) -> int:
        """
        Look up a symbol value and create reference if symbol is undefined.
        :param context: items used while parsing.
        :type context: Context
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
            return self.add(context, name, 0, pos)

    def unresolved(self, output) -> bool:
        """
        list all unresolved symbols
        :return: True if there are unresolved symbols.
        :rtype: bool
        """
        is_first = True
        got_one = False

        for sym_name, sym in self.syms.items():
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
        for sym_name, sym in self.syms.items():
            stdx = strindx.add(sym_name)
            result.extend([stdx, sym[self.val_idx]])
        return result


__all__ = [SymbolTable]

# EndFile: symboltable.py
