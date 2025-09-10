from .runtime import RTResult, Context, SymbolTable
from .values import Number, String, List, Dictionary
from .functions import Function, BuiltInFunction
from .builtins import create_builtins
from .errors import RTError
from .lexer import Lexer
from .parser import Parser

class Interpreter:
    def visit(self, node, context):
        method_name = f'visit_{type(node).__name__}'
        method = getattr(self, method_name, self.no_visit_method)
        return method(node, context)

    def no_visit_method(self, node, context):
        raise Exception(f'No visit_{type(node).__name__} method defined')

    # Node visitors
    def visit_NumberNode(self, node, context):
        return RTResult().success(Number(node.tok.value).set_context(context).set_pos(node.pos_start, node.pos_end))

    def visit_StringNode(self, node, context):
        return RTResult().success(String(node.tok.value).set_context(context).set_pos(node.pos_start, node.pos_end))

    def visit_ListNode(self, node, context):
        res = RTResult()
        elements = []
        for element_node in node.element_nodes:
            element = res.register(self.visit(element_node, context))
            if res.should_return(): return res
            elements.append(element)
        return res.success(List(elements).set_context(context).set_pos(node.pos_start, node.pos_end))

    def visit_DictNode(self, node, context):
        res = RTResult()
        pairs = {}
        for key_node, value_node in node.pairs:
            key_val = res.register(self.visit(key_node, context))
            if res.should_return(): return res
            val = res.register(self.visit(value_node, context))
            if res.should_return(): return res
            # keys should be primitive: String or Number
            if isinstance(key_val, String):
                pairs[key_val.value] = val
            elif isinstance(key_val, Number):
                pairs[key_val.value] = val
            else:
                return res.failure(RTError(key_node.pos_start, key_node.pos_end, "Invalid dict key type", context))
        return res.success(Dictionary(pairs).set_context(context).set_pos(node.pos_start, node.pos_end))

    def visit_VarAccessNode(self, node, context):
        res = RTResult()
        var_name = node.var_name_tok.value
        value = context.symbol_table.get(var_name)
        if value is None:
            return res.failure(RTError(node.pos_start, node.pos_end, f"'{var_name}' is not defined", context))
        value = value.copy().set_pos(node.pos_start, node.pos_end).set_context(context)
        return res.success(value)

    def visit_VarAssignNode(self, node, context):
        res = RTResult()
        var_name = node.var_name_tok.value
        value = res.register(self.visit(node.value_node, context))
        if res.should_return(): return res
        context.symbol_table.set(var_name, value)
        return res.success(value)

    def visit_BinOpNode(self, node, context):
        res = RTResult()
        left = res.register(self.visit(node.left_node, context))
        if res.should_return(): return res
        right = res.register(self.visit(node.right_node, context))
        if res.should_return(): return res

        if node.op_tok.type == 'PLUS':
            result, error = left.added_to(right)
        elif node.op_tok.type == 'MINUS':
            result, error = left.subbed_by(right)
        elif node.op_tok.type == 'MUL':
            result, error = left.multed_by(right)
        elif node.op_tok.type == 'DIV':
            result, error = left.dived_by(right)
        elif node.op_tok.type == 'POW':
            result, error = left.powed_by(right)
        elif node.op_tok.type == 'EE':
            result, error = left.get_comparison_eq(right)
        elif node.op_tok.type == 'NE':
            result, error = left.get_comparison_ne(right)
        elif node.op_tok.type == 'LT':
            result, error = left.get_comparison_lt(right)
        elif node.op_tok.type == 'GT':
            result, error = left.get_comparison_gt(right)
        elif node.op_tok.type == 'LTE':
            result, error = left.get_comparison_lte(right)
        elif node.op_tok.type == 'GTE':
            result, error = left.get_comparison_gte(right)
        else:
            return res.failure(RTError(node.pos_start, node.pos_end, "Unknown binary operator", context))

        if error:
            return res.failure(error)
        else:
            return res.success(result.set_pos(node.pos_start, node.pos_end).set_context(context))

    def visit_UnaryOpNode(self, node, context):
        res = RTResult()
        number = res.register(self.visit(node.node, context))
        if res.should_return(): return res

        if node.op_tok.type == 'MINUS':
            number, error = number.multed_by(Number(-1))
        elif node.op_tok.type == 'PLUS':
            number, error = number, None
        elif node.op_tok.matches('KEYWORD', 'not'):
            number, error = number.notted()
        else:
            return res.failure(RTError(node.pos_start, node.pos_end, "Unknown unary operator", context))

        if error:
            return res.failure(error)
        else:
            return res.success(number.set_pos(node.pos_start, node.pos_end).set_context(context))

    def visit_IfNode(self, node, context):
        res = RTResult()
        for condition, expr, is_block in node.cases:
            condition_value = res.register(self.visit(condition, context))
            if res.should_return(): return res
            if condition_value.is_true():
                if is_block:
                    return res.register(self.visit(expr, context))
                else:
                    return res.register(self.visit(expr, context))
        if node.else_case:
            else_expr, is_block = node.else_case
            if is_block:
                return res.register(self.visit(else_expr, context))
            else:
                return res.register(self.visit(else_expr, context))
        return res.success(Number.null)

    def visit_ForNode(self, node, context):
        res = RTResult()
        start_value = res.register(self.visit(node.start_value_node, context))
        if res.should_return(): return res
        end_value = res.register(self.visit(node.end_value_node, context))
        if res.should_return(): return res

        if node.step_value_node:
            step_value = res.register(self.visit(node.step_value_node, context))
            if res.should_return(): return res
        else:
            step_value = Number(1)

        i = start_value.value
        result = Number.null
        while (i < end_value.value) if step_value.value > 0 else (i > end_value.value):
            context.symbol_table.set(node.var_name_tok.value, Number(i))
            i += step_value.value
            value = res.register(self.visit(node.body_node, context))
            if res.should_return():
                if res.loop_should_continue:
                    continue
                if res.loop_should_break:
                    break
                return res
            result = value
        return res.success(result if not node.should_return_null else Number.null)

    def visit_WhileNode(self, node, context):
        res = RTResult()
        while True:
            condition = res.register(self.visit(node.condition_node, context))
            if res.should_return(): return res
            if not condition.is_true():
                break
            value = res.register(self.visit(node.body_node, context))
            if res.should_return():
                if res.loop_should_continue:
                    continue
                if res.loop_should_break:
                    break
                return res
        return res.success(Number.null)

    def visit_FuncDefNode(self, node, context):
        res = RTResult()
        func_name = node.var_name_tok.value if node.var_name_tok else None
        body_node = node.body_node
        arg_names = [arg.value for arg in node.arg_name_toks]
        func_value = Function(func_name, body_node, arg_names, node.should_auto_return).set_context(context).set_pos(node.pos_start, node.pos_end)
        if func_name:
            context.symbol_table.set(func_name, func_value)
        return res.success(func_value)

    def visit_CallNode(self, node, context):
        res = RTResult()
        value_to_call = res.register(self.visit(node.node_to_call, context))
        if res.should_return(): return res
        args = []
        for arg_node in node.arg_nodes:
            args.append(res.register(self.visit(arg_node, context)))
            if res.should_return(): return res
        return_value = res.register(value_to_call.execute(args))
        if res.should_return(): return res
        return res.success(return_value)

    def visit_ReturnNode(self, node, context):
        res = RTResult()
        if node.node_to_return:
            value = res.register(self.visit(node.node_to_return, context))
            if res.should_return(): return res
        else:
            value = Number.null
        return res.success_return(value)

    def visit_ContinueNode(self, node, context):
        return RTResult().success_continue()

    def visit_BreakNode(self, node, context):
        return RTResult().success_break()

def run(fn, text):
    # Generate tokens
    lexer = Lexer(fn, text)
    tokens, error = lexer.make_tokens()
    if error: return None, error

    # Generate AST
    parser = Parser(tokens)
    ast = parser.parse()
    if ast.error: return None, ast.error

    # Run program
    interpreter = Interpreter()
    context = Context('<program>')
    context.symbol_table = create_builtins()
    result = interpreter.visit(ast.node, context)

    return result.value, result.error