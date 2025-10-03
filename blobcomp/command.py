""" File: command.py - Definitions for blob commands """
__author__ = "Steven A. McClain"

from blobcomp.scenereader import (print_scene_pointer, parse_scene_pointer)

from blobcomp.parserutils import (parse_int, print_int,
                                  parse_signed, print_signed,
                                  parse_time, print_time,
                                  parse_code_pointer, print_code_pointer)

CMD_PARSER = 0
CMD_PRINTER = 1


class Cmd:
    cmd_end = 0     # end                     -- stop running.

    cmd_upda = 1    # upda                    -- update leds that need updating.
    cmd_yiel = 2    # yiel                    -- wait until next tick.
    cmd_wait = 3    # wait (n)                -- wait for (n) milli-seconds.
    cmd_paus = 4    # paus (n)                -- wait for (n) ticks.

    cmd_jump = 5    # jump (n)                -- jump to a new line in routine.
    cmd_call = 6    # call (n)                -- call a sub routine.
    cmd_repe = 7    # repe (n)                -- repeat the next line (n) times.

    cmd_sphy = 8    # sphy (s)                -- set current led string (1->8 is physical string), 0 is current, <1 all.
    cmd_scen = 9    # scen (n)                -- paint scene (n).
    cmd_rend = 10   # scen (n)                -- paint scene (n), no update.

    cmd_shif = 11   # shif (+/-n)             -- shift led color values (values that are shifted off the end are lost).
    cmd_rota = 12   # rota (+/-n)             -- rotate led value. (end wraps).
    cmd_morp = 13   # morp (t) [scene] (n)    -- morph current scene into new scene (n) over (t) seconds.

    cmd_trig = 14   # trig (engm) (trig)      -- cause engines in mask to trigger
    cmd_intr = 15   # intr (engm) (trig)      -- interrupt current routine.
    cmd_queu = 16   # queu (engm) (trig)      -- add routine to queue.

    cmd_set = 17    # SET <var> <val>         -- Set a variable to a value.
    cmd_get = 18    # GET <var>			      -- Get value (into accumulator)
    cmd_mov = 19    # MOV <var> <var>         -- Move variable value to another variable.

    cmd_add = 20    # ADD <val>			      -- Add a value to accumulator.
    cmd_sub = 21    # SUB <val>			      -- Subtract a value from accumulator.
    cmd_mul = 22    # MUL <val>			      -- Multiply accumulator by a value.
    cmd_div = 23    # DIV <val>			      -- Divide accumulator by a value.
    cmd_mod = 24    # MOD <val>			      -- Divide accumulator by a value and store remainder to accumulator.

    cmd_inc = 25    # INC 				      -- Increment accumulator (add one).
    cmd_dec = 26    # DEC 				      -- Decrement accumulator (subtract one).

    cmd_and = 27    # AND <val>			      -- Bitwise AND a value with accumulator.
    cmd_or = 28     # OR <val>			      -- Bitwise OR a value with accumulator.
    cmd_xor = 29    # XOR <val>			      -- Bitwise XOR a value with accumulator.
    cmd_not = 30    # NOT				      -- Bitwise complement value in accumulator.

    cmd_shl = 31    # SHL <n>				  -- Bitwise shift value in accumulator left.
    cmd_shr = 32    # SHR <n>				  -- Bitwise shift value in accumulator right.
    cmd_rol = 33    # ROL <n>				  -- Bitwise rotate value in accumulator left.
    cmd_ror = 34    # ROR <n>				  -- Bitwise rotate value in accumulator right.

    cmd_push = 35   # PUSH <var>			  -- Push variable onto stack (if var is omitted then accumulator is used)
    cmd_pop = 36    # POP <var>			      -- Push stack into variable (if var is omitted then accumulator is used)

    cmd_tst = 37    # TST <val>			      -- Subtract a value from accumulator (set flags and discard result).
    cmd_beq = 38    # BEQ (cp)			      -- Branch if accumulator is zero.
    cmd_bne = 39    # BNE (cp)			      -- Branch if accumulator is not zero.
    cmd_bra = 40    # BRA (cp)			      -- Branch always.

    cmd_mask = 0x0000FFFF
    arg1_is_variable = (1 << 29)
    arg2_is_variable = (1 << 30)

    cmd = {'call': cmd_call, 'jump': cmd_jump, 'repe': cmd_repe,
           'wait': cmd_wait, 'paus': cmd_paus, 'yiel': cmd_yiel,
           'upda': cmd_upda, 'sphy': cmd_sphy, 'scen': cmd_scen,
           'rend': cmd_rend, 'shif': cmd_shif, 'rota': cmd_rota,
           'morp': cmd_morp, 'intr': cmd_intr, 'queu': cmd_queu, 'set': cmd_set, 'get': cmd_get,
           'mov': cmd_mov, 'add': cmd_add, 'sub': cmd_sub, 'mul': cmd_mul, 'div': cmd_div,
           'mod': cmd_mod, 'inc': cmd_inc, 'dec': cmd_dec, 'and': cmd_and, 'or': cmd_or,
           'xor': cmd_xor, 'not': cmd_not, 'push': cmd_push, 'pop': cmd_pop, 'tst': cmd_tst,
           'beq': cmd_beq, 'bne': cmd_bne, 'bra': cmd_bra,
           'shl': cmd_shl, 'shr': cmd_shr, 'rol': cmd_rol, 'ror': cmd_ror,

           # 'trig': cmd_trig, 'phys': cmd_phys,
           'end': cmd_end}

    cmd_idx = {cmd_call: 'call', cmd_jump: 'jump', cmd_repe: 'repe',
               cmd_wait: 'wait', cmd_paus: 'paus', cmd_yiel: 'yiel',
               cmd_upda: 'upda', cmd_sphy: 'sphy', cmd_scen: 'scen',
               cmd_rend: 'rend', cmd_shif: 'shif', cmd_rota: 'rota',
               cmd_morp: 'morp', cmd_intr: 'intr', cmd_queu: 'queu', cmd_set: 'set', cmd_get: 'get',
               cmd_mov: 'mov', cmd_add: 'add', cmd_sub: 'sub', cmd_mul: 'mul', cmd_div: 'div',
               cmd_mod: 'mod', cmd_inc: 'inc', cmd_dec: 'dec', cmd_and: 'and', cmd_or: 'or',
               cmd_xor: 'xor', cmd_not: 'not', cmd_push: 'push', cmd_pop: 'pop', cmd_tst: 'tst',
               cmd_beq: 'beq', cmd_bne: 'bne', cmd_bra: 'bra',
               cmd_shl: 'shl', cmd_shr: 'shr', cmd_rol: 'rol', cmd_ror: 'ror',
               # cmd_trig: 'trig', cmd_phys: 'phys',
               cmd_end: 'end'}

    args = {'upda': [[], []],
            'call': [[parse_code_pointer], [print_code_pointer]],
            'jump': [[parse_code_pointer], [print_code_pointer]],
            'repe': [[parse_int, parse_code_pointer], [print_int, print_code_pointer]],
            'wait': [[parse_time], [print_time]],
            'paus': [[parse_int], [print_int]],
            'yiel': [[], []],
            'sphy': [[parse_int], [print_int]],
            'scen': [[parse_scene_pointer], [print_scene_pointer]],
            'rend': [[parse_scene_pointer], [print_scene_pointer]],
            'shif': [[parse_signed], [print_signed]],
            'rota': [[parse_signed], [print_signed]],
            'intr': [[parse_code_pointer], [print_code_pointer]],
            'queu': [[parse_code_pointer], [print_code_pointer]],
            'morp': [[parse_time, parse_scene_pointer], [print_time, print_scene_pointer]],
            'set': [[], []],
            'get': [[], []],
            'mov': [[], []],
            'add': [[], []],
            'sub': [[], []],
            'mul': [[], []],
            'div': [[], []],
            'mod': [[], []],
            'inc': [[], []],
            'dec': [[], []],
            'and': [[], []],
            'or': [[], []],
            'xor': [[], []],
            'not': [[], []],
            'shl': [[], []],
            'shr': [[], []],
            'rol': [[], []],
            'ror': [[], []],
            'push': [[], []],
            'pop': [[], []],
            'tst': [[], []],
            'beq': [[], []],
            'bne': [[], []],
            'bra': [[], []],

            # 'trig': [[parse_int, parse_code_pointer], [print_int, print_code_pointer]],
            # 'phys': [[parse_int, parse_int], [print_int, print_int]],
            'end': [[], []]}


def parser(name):
    return (Cmd.cmd[name], Cmd.args[name][CMD_PARSER]) if name in Cmd.cmd else (None, None)


def printer(name):
    return Cmd.args[name][CMD_PRINTER] if name in Cmd.cmd else None


__all__ = [Cmd, parser, printer]


# EndFile: command.py
