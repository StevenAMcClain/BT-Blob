""" files - names and extensions for blob files """
__author__ = "Steven A. McClain"
__version__ = "0.1a"

#
# from os import path
#
# from symboltable import SymbolTable
# from scenereader import SceneTable, read_scene_lib

BLOB_BASE_DIRECTORY = 'blobs/'
BLOB_EXTENSION = '.blob'
BINB_EXTENSION = '.binb'
BLIB_EXTENSION = '.blib'


def blob_filename(name: str) -> str:
    return f"{BLOB_BASE_DIRECTORY}{name}{BLOB_EXTENSION}"


def binb_filename(name: str) -> str:
    return f"{BLOB_BASE_DIRECTORY}{name}{BINB_EXTENSION}"


def blib_filename(name: str) -> str:
    return f"{BLOB_BASE_DIRECTORY}{name}{BLIB_EXTENSION}"


__all__ = [BLOB_BASE_DIRECTORY, BLOB_EXTENSION, BINB_EXTENSION, BLIB_EXTENSION,
           blob_filename, binb_filename, blib_filename]

# EndFile: blobfiles.py
