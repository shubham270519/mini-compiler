class Node:
    pass

class Number(Node):
    def __init__(self, value):
        self.value = int(value)

class String(Node):
    def __init__(self, value):
        self.value = value  

class Var(Node):
    def __init__(self, name):
        self.name = name

class BinOp(Node):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

class Assignment(Node):
    def __init__(self, name, expr, is_declaration=False):
        self.name = name
        self.expr = expr
        self.is_declaration = is_declaration  

class Print(Node):
    def __init__(self, expr):
        self.expr = expr

class IfElse(Node):
    def __init__(self, condition, true_block, false_block=None):
        self.condition = condition
        self.true_block = true_block
        self.false_block = false_block

class While(Node):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body

class Block(Node):
    def __init__(self, statements):
        self.statements = statements

class FunctionDef(Node):
    def __init__(self, name, params, body):
        self.name = name
        self.params = params
        self.body = body

class FunctionCall(Node):
    def __init__(self, name, args):
        self.name = name
        self.args = args
