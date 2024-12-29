""" blob builder - turn blob text file into binary blob file """
__author__ = "Steven A. McClain"
__version__ = "0.1a"

# from scenereader import SceneTable
# from symboltable import SymbolTable


class Context:
    def __init__(self):
        self.filename = ""    # name of current file.
        self.line_count = 0   # line counter for blob files.
        self.vstring = None   # virtual led strings.
        self.symtab = None    # symbol table for programs.
        self.scenetab = None  # scenes for blob
        self.scenelib = []    # library of predefined scenes.
        self.triggers = {}    # trigger table.
        self.parser = None    # current parser.
        self.strindx = None   # String table.
        self.output = None    # String for output.

    def pos(self) -> str:
        return f"line {self.line_count} in file '{self.filename}'"

    def save(self) -> (int, str):
        return self.line_count, self.filename

    def restore(self, sav):
        line, file = sav
        self.line_count = line
        self.filename = file


__all__ = [Context]

# EndFile: context.py
