""" File: command.py - Definitions for blob commands """
__author__ = "Steven A. McClain"

from blobcomp.scenereader import (print_scene_pointer, parse_scene_pointer)

from blobcomp.parserutils import (parse_int, print_int,
                                  parse_signed, print_signed,
                                  parse_time, print_time,
                                  parse_code_pointer, print_code_pointer)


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


__all__ = [Cmd, parser, printer]


# EndFile: command.py
