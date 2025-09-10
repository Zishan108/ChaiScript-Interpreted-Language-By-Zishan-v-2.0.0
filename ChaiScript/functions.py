from .runtime import Context, SymbolTable, RTResult
from .values import Number, String, List
from .errors import RTError

class BaseFunction(Number):  # lightweight reuse: functions are Value-like
    def __init__(self, name):
        super().__init__(0)
        self.name = name or "<anonymous>"

    def generate_new_context(self):
        new_context = Context(self.name, self.context, self.pos_start)
        new_context.symbol_table = SymbolTable(new_context.parent.symbol_table if new_context.parent else None)
        return new_context

    def check_args(self, arg_names, args):
        res = RTResult()
        if len(args) > len(arg_names):
            return res.failure(RTError(self.pos_start, self.pos_end, f"{len(args)-len(arg_names)} too many args passed into {self}", self.context))
        if len(args) < len(arg_names):
            return res.failure(RTError(self.pos_start, self.pos_end, f"{len(arg_names)-len(args)} too few args passed into {self}", self.context))
        return res.success(None)

    def populate_args(self, arg_names, args, exec_ctx):
        for i in range(len(args)):
            arg_name = arg_names[i]
            arg_value = args[i]
            arg_value.set_context(exec_ctx)
            exec_ctx.symbol_table.set(arg_name, arg_value)

    def check_and_populate_args(self, arg_names, args, exec_ctx):
        res = RTResult()
        res.register(self.check_args(arg_names, args))
        if res.should_return(): return res
        self.populate_args(arg_names, args, exec_ctx)
        return res.success(None)

class Function(BaseFunction):
    def __init__(self, name, body_node, arg_names, should_auto_return):
        super().__init__(name)
        self.body_node = body_node
        self.arg_names = arg_names
        self.should_auto_return = should_auto_return

    def execute(self, args):
        res = RTResult()
        from interpreter import Interpreter
        interpreter = Interpreter()
        exec_ctx = self.generate_new_context()

        res.register(self.check_and_populate_args(self.arg_names, args, exec_ctx))
        if res.should_return(): return res

        value = res.register(interpreter.visit(self.body_node, exec_ctx))
        if res.should_return() and res.func_return_value == None: return res

        ret_value = (value if self.should_auto_return else None) or res.func_return_value or Number.null
        return res.success(ret_value)

    def copy(self):
        copy = Function(self.name, self.body_node, self.arg_names, self.should_auto_return)
        copy.set_context(self.context)
        copy.set_pos(self.pos_start, self.pos_end)
        return copy

    def __repr__(self):
        return f"<function {self.name}>"

class BuiltInFunction(BaseFunction):
    def __init__(self, name):
        super().__init__(name)

    def execute(self, args):
        res = RTResult()
        exec_ctx = self.generate_new_context()
        method_name = f'execute_{self.name}'
        method = getattr(self, method_name, self.no_visit_method)
        res.register(self.check_and_populate_args(method.arg_names, args, exec_ctx))
        if res.should_return(): return res
        return_value = res.register(method(exec_ctx))
        if res.should_return(): return res
        return res.success(return_value)

    def no_visit_method(self, node, context):
        raise Exception(f'No execute_{self.name} method defined')

    def copy(self):
        copy = BuiltInFunction(self.name)
        copy.set_context(self.context)
        copy.set_pos(self.pos_start, self.pos_end)
        return copy

    def __repr__(self):
        return f"<built-in function {self.name}>"

    # Builtins implemented below are examples; add more as needed.
    def execute_print(self, exec_ctx):
        value = exec_ctx.symbol_table.get('value')
        if isinstance(value, (String, Number)):
            output = str(value.value)
        elif isinstance(value, List):
            output = ', '.join([str(x) for x in value.elements])
        else:
            output = str(value)
        print(output)
        return RTResult().success(Number.null)
    execute_print.arg_names = ['value']

    def execute_input(self, exec_ctx):
        prompt = exec_ctx.symbol_table.get('value')
        if prompt is None:
            prompt = ''
        else:
            prompt = str(prompt.value) if isinstance(prompt, (String, Number)) else str(prompt)
        text = input(prompt)
        return RTResult().success(String(text))
    execute_input.arg_names = ['value']

    def execute_input_int(self, exec_ctx):
        prompt = exec_ctx.symbol_table.get('value')
        if prompt is None:
            prompt = ''
        else:
            prompt = str(prompt.value) if isinstance(prompt, (String, Number)) else str(prompt)
        while True:
            text = input(prompt)
            try:
                num = int(text)
                break
            except:
                print(f"'{text}' must be an integer. Try again!")
        return RTResult().success(Number(num))
    execute_input_int.arg_names = ['value']

    def execute_len(self, exec_ctx):
        val = exec_ctx.symbol_table.get('value')
        if isinstance(val, List):
            return RTResult().success(Number(len(val.elements)))
        elif isinstance(val, String):
            return RTResult().success(Number(len(val.value)))
        else:
            return RTResult().failure(RTError(self.pos_start, self.pos_end, "Argument must be a list or string", exec_ctx))
    execute_len.arg_names = ['value']
