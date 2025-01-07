""" blob builder - turn blob text file into binary blob file """
__author__ = "Steven A. McClain"
__version__ = "0.1a"

# from scenereader import SceneTable
# from symboltable import SymbolTable


class Context:
    def __init__(self):
        self.error_count = 0  # number of errors encountered.

        self.output = None    # function for output.
        self.filename = ""    # name of current file.
        self.line_count = 0   # line counter for blob files.
        self.parser = None    # current parser.

        self.phystrs = []     # Physical LED strings
        self.strindx = None   # String table.
        self.varstab = None   # variables table.
        self.symtab = None    # symbol table for programs.

        self.vstring = None   # virtual led strings.
        self.scenetab = None  # scenes for blob
        self.scenelib = []    # library of predefined scenes.
        self.triggers = {}    # trigger table.

    def pos(self) -> str:
        return f"line {self.line_count} in file '{self.filename}'"

    def save(self) -> (int, str):
        return self.line_count, self.filename

    def restore(self, sav):
        line, file = sav
        self.line_count = line
        self.filename = file

    def error(self, msg, end='\n'):
        self.error_count = self.error_count + 1
        self.output(msg, end)


__all__ = [Context]

# EndFile: context.py
