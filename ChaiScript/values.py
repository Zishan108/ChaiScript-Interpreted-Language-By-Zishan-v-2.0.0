from .runtime import RTResult
from .errors import RTError
import math

class Value:
    def __init__(self):
        self.set_pos()
        self.set_context()

    def set_pos(self, pos_start=None, pos_end=None):
        self.pos_start = pos_start
        self.pos_end = pos_end
        return self

    def set_context(self, context=None):
        self.context = context
        return self

    def added_to(self, other): return None, self.illegal_operation(other)
    def subbed_by(self, other): return None, self.illegal_operation(other)
    def multed_by(self, other): return None, self.illegal_operation(other)
    def dived_by(self, other): return None, self.illegal_operation(other)
    def powed_by(self, other): return None, self.illegal_operation(other)
    def get_comparison_eq(self, other): return None, self.illegal_operation(other)
    def get_comparison_ne(self, other): return None, self.illegal_operation(other)
    def get_comparison_lt(self, other): return None, self.illegal_operation(other)
    def get_comparison_gt(self, other): return None, self.illegal_operation(other)
    def get_comparison_lte(self, other): return None, self.illegal_operation(other)
    def get_comparison_gte(self, other): return None, self.illegal_operation(other)
    def anded_by(self, other): return None, self.illegal_operation(other)
    def ored_by(self, other): return None, self.illegal_operation(other)
    def notted(self): return None, self.illegal_operation()
    def execute(self, args): return RTResult().failure(self.illegal_operation())
    def copy(self): raise Exception('No copy method defined')
    def is_true(self): return False

    def illegal_operation(self, other=None):
        if not other:
            other = self
        return RTError(self.pos_start, other.pos_end, 'Illegal operation', self.context)

class Number(Value):
    def __init__(self, value):
        super().__init__()
        self.value = value

    def added_to(self, other):
        if isinstance(other, Number):
            return Number(self.value + other.value).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def subbed_by(self, other):
        if isinstance(other, Number):
            return Number(self.value - other.value).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def multed_by(self, other):
        if isinstance(other, Number):
            return Number(self.value * other.value).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def dived_by(self, other):
        if isinstance(other, Number):
            if other.value == 0:
                return None, RTError(other.pos_start, other.pos_end, 'Division by zero', self.context)
            return Number(self.value / other.value).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def powed_by(self, other):
        if isinstance(other, Number):
            return Number(self.value ** other.value).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def get_comparison_eq(self, other):
        if isinstance(other, Number):
            return Number(1 if self.value == other.value else 0).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def get_comparison_ne(self, other):
        if isinstance(other, Number):
            return Number(1 if self.value != other.value else 0).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def get_comparison_lt(self, other):
        if isinstance(other, Number):
            return Number(1 if self.value < other.value else 0).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def get_comparison_gt(self, other):
        if isinstance(other, Number):
            return Number(1 if self.value > other.value else 0).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def get_comparison_lte(self, other):
        if isinstance(other, Number):
            return Number(1 if self.value <= other.value else 0).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def get_comparison_gte(self, other):
        if isinstance(other, Number):
            return Number(1 if self.value >= other.value else 0).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def anded_by(self, other):
        if isinstance(other, Number):
            return Number(1 if (self.value and other.value) else 0).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def ored_by(self, other):
        if isinstance(other, Number):
            return Number(1 if (self.value or other.value) else 0).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def notted(self):
        return Number(0 if self.value else 1).set_context(self.context), None

    def copy(self):
        copy = Number(self.value)
        copy.set_pos(self.pos_start, self.pos_end)
        copy.set_context(self.context)
        return copy

    def is_true(self):
        return self.value != 0

    def __str__(self):
        return str(self.value)

Number.null = Number(0)
Number.true = Number(1)
Number.false = Number(0)
Number.math_PI = Number(math.pi)
Number.math_E = Number(math.e)

class String(Value):
    def __init__(self, value):
        super().__init__()
        self.value = value

    def added_to(self, other):
        if isinstance(other, String):
            return String(self.value + other.value).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def multed_by(self, other):
        if isinstance(other, Number):
            return String(self.value * int(other.value)).set_context(self.context), None
        return None, Value.illegal_operation(self, other)

    def is_true(self):
        return len(self.value) > 0

    def copy(self):
        copy = String(self.value)
        copy.set_pos(self.pos_start, self.pos_end)
        copy.set_context(self.context)
        return copy

    def __str__(self):
        return self.value

class List(Value):
    def __init__(self, elements):
        super().__init__()
        self.elements = elements

    def added_to(self, other):
        new_list = self.copy()
        new_list.elements.append(other)
        return new_list, None

    def subbed_by(self, other):
        if isinstance(other, Number):
            new_list = self.copy()
            try:
                new_list.elements.pop(int(other.value))
                return new_list, None
            except:
                return None, RTError(other.pos_start, other.pos_end, 'Element index out of bounds', self.context)
        else:
            return None, Value.illegal_operation(self, other)

    def multed_by(self, other):
        if isinstance(other, List):
            new_list = self.copy()
            new_list.elements.extend(other.elements)
            return new_list, None
        else:
            return None, Value.illegal_operation(self, other)

    def dived_by(self, other):
        if isinstance(other, Number):
            try:
                return self.elements[int(other.value)], None
            except:
                return None, RTError(other.pos_start, other.pos_end, 'Index out of bounds', self.context)
        else:
            return None, Value.illegal_operation(self, other)

    def copy(self):
        copy = List(self.elements.copy())
        copy.set_pos(self.pos_start, self.pos_end)
        copy.set_context(self.context)
        return copy

    def __str__(self):
        return ", ".join([str(x) for x in self.elements])

class Dictionary(Value):
    def __init__(self, elements):
        super().__init__()
        self.elements = elements  # keys are primitive (str/number) mapped to Value objects

    def get(self, key, default=None):
        return self.elements.get(key, default if default else Number.null)

    def has(self, key):
        if isinstance(key, (String, Number)):
            key_value = key.value
            return Number.true if key_value in self.elements else Number.false
        return RTError(self.pos_start, self.pos_end, "Key must be string or number", self.context)

    def keys(self):
        keys = []
        for k in self.elements.keys():
            keys.append(String(k) if isinstance(k, str) else Number(k))
        return List(keys)

    def values(self):
        return List(list(self.elements.values()))

    def items(self):
        items = []
        for k,v in self.elements.items():
            key = String(k) if isinstance(k, str) else Number(k)
            items.append(List([key, v]))
        return List(items)

    def pop(self, key, default=None):
        return self.elements.pop(key, default if default else Number.null)

    def update(self, other_dict):
        if not isinstance(other_dict, Dictionary):
            return None, RTError(self.pos_start, self.pos_end, "Argument must be a dictionary", self.context)
        self.elements.update(other_dict.elements)
        return Number.null, None

    def clear(self):
        self.elements.clear()
        return Number.null

    def copy(self):
        return Dictionary(self.elements.copy())

    def __repr__(self):
        pairs = []
        for k, v in self.elements.items():
            key_repr = repr(k) if isinstance(k, str) else str(k)
            pairs.append(f"{key_repr}: {repr(v)}")
        return "{" + ", ".join(pairs) + "}"
