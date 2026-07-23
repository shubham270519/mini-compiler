 from ast_nodes import *

class InterpreterError(Exception):
    pass

class Interpreter:
    def __init__(self):
        self.env = [{}]
        self.functions = {}

    def current_env(self):
        return self.env[-1]

    def push_env(self):
        self.env.append({})

    def pop_env(self):
        self.env.pop()

    def eval(self, node):
        if isinstance(node, Block):
            for stmt in node.statements:
                self.eval(stmt)

        elif isinstance(node, Number):
            return int(node.value)

        elif isinstance(node, String):
            return node.value[1:-1]

        elif isinstance(node, Var):
            for scope in reversed(self.env):
                if node.name in scope:
                    return scope[node.name]
            raise InterpreterError(f"Variable '{node.name}' not defined")

        elif isinstance(node, BinOp):
            left = self.eval(node.left)
            right = self.eval(node.right)

            if node.op == '+':
                return left + right
            elif node.op == '-':
                return left - right
            elif node.op == '*':
                return left * right
            elif node.op == '/':
                if right == 0:
                    raise InterpreterError("Division by zero")
                return left / right
            elif node.op == '==':
                return left == right
            elif node.op == '!=':
                return left != right
            elif node.op == '>':
                return left > right
            elif node.op == '<':
                return left < right
            elif node.op == '>=':
                return left >= right
            elif node.op == '<=':
                return left <= right
            else:
                raise InterpreterError(f"Unknown operator: {node.op}")

        elif isinstance(node, Assignment):
            val = self.eval(node.expr)
            if node.is_declaration:
                if node.name in self.current_env():
                    raise InterpreterError(f"Variable '{node.name}' already declared in this scope")
                self.current_env()[node.name] = val
            else:
                for scope in reversed(self.env):
                    if node.name in scope:
                        scope[node.name] = val
                        break
                else:
                    raise InterpreterError(f"Variable '{node.name}' not defined")

        elif isinstance(node, Print):
            value = self.eval(node.expr)
            print(value)

        elif isinstance(node, IfElse):
            condition = self.eval(node.condition)
            if condition:
                self.eval(node.true_block)
            elif node.false_block:
                self.eval(node.false_block)

        elif isinstance(node, While):
            while self.eval(node.condition):
                self.eval(node.body)

        elif isinstance(node, FunctionDef):
            self.functions[node.name] = node

        elif isinstance(node, FunctionCall):
            if node.name not in self.functions:
                raise InterpreterError(f"Function '{node.name}' not defined")

            func = self.functions[node.name]
            args = [self.eval(arg) for arg in node.args]

            if len(args) != len(func.params):
                raise InterpreterError(f"{func.name}() takes {len(func.params)} arguments but {len(args)} were given")

            self.push_env()
            for param, arg_val in zip(func.params, args):
                self.current_env()[param] = arg_val
            try:
                self.eval(func.body)
            finally:
                self.pop_env()

        else:
            raise InterpreterError(f"Unknown node type: {type(node).__name__}")
