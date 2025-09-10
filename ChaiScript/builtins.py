from .functions import BuiltInFunction
from .values import Number, String, List, Dictionary
from .runtime import RTResult
from .errors import RTError
import os

def create_builtins():
    builtins = {}

    def wrap(name):
        f = BuiltInFunction(name)
        f.set_pos(None, None)
        return f

    builtins['print'] = wrap('print')
    builtins['input'] = wrap('input')
    builtins['input_int'] = wrap('input_int')
    builtins['len'] = wrap('len')

    # Add default constants
    builtins['null'] = Number.null
    builtins['true'] = Number.true
    builtins['false'] = Number.false
    builtins['PI'] = Number.math_PI
    builtins['E'] = Number.math_E

    return builtins
