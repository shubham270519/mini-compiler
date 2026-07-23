from ast_nodes import *

class ParserError(Exception):
    pass

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else (None, None)

    def eat(self, kind):
        tok_kind, value = self.current()
        if tok_kind != kind:
            raise ParserError(f"Expected {kind}, got {tok_kind}")
        self.pos += 1
        return value

    def match(self, *expected):
        tok_kind, _ = self.current()
        return tok_kind in expected

    def parse(self):
        statements = []
        while self.current()[0] is not None:
            statements.append(self.statement())
        return Block(statements)

    def statement(self):
        tok_kind, _ = self.current()
        if tok_kind == 'LET':
            return self.var_decl()
        elif tok_kind == 'ID':
            return self.assignment_or_call()
        elif tok_kind == 'PRINT':
            return self.print_stmt()
        elif tok_kind == 'IF':
            return self.if_stmt()
        elif tok_kind == 'WHILE':
            return self.while_stmt()
        elif tok_kind == 'FN':
            return self.func_def()
        elif tok_kind == 'LBRACE':
            return self.block()
        else:
            raise ParserError(f"Unknown statement start: {tok_kind}")

    def var_decl(self):
        self.eat('LET')
        name = self.eat('ID')
        self.eat('ASSIGN')
        expr = self.expression()
        self.eat('SEMICOLON')
        return Assignment(name, expr, is_declaration=True)

    def assignment_or_call(self):
        name = self.eat('ID')
        if self.match('ASSIGN'):
            self.eat('ASSIGN')
            expr = self.expression()
            self.eat('SEMICOLON')
            return Assignment(name, expr)
        elif self.match('LPAREN'):
            args = self.arguments()
            self.eat('SEMICOLON')
            return FunctionCall(name, args)
        else:
            raise ParserError("Invalid statement after identifier")

    def print_stmt(self):
        self.eat('PRINT')
        expr = self.expression()
        self.eat('SEMICOLON')
        return Print(expr)

    def if_stmt(self):
        self.eat('IF')
        self.eat('LPAREN')
        condition = self.expression()
        self.eat('RPAREN')
        true_block = self.block()
        false_block = None
        if self.match('ELSE'):
            self.eat('ELSE')
            false_block = self.block()
        return IfElse(condition, true_block, false_block)

    def while_stmt(self):
        self.eat('WHILE')
        self.eat('LPAREN')
        condition = self.expression()
        self.eat('RPAREN')
        body = self.block()
        return While(condition, body)

    def func_def(self):
        self.eat('FN')
        name = self.eat('ID')
        self.eat('LPAREN')
        params = []
        if self.match('ID'):
            params.append(self.eat('ID'))
            while self.match('COMMA'):
                self.eat('COMMA')
                params.append(self.eat('ID'))
        self.eat('RPAREN')
        body = self.block()
        return FunctionDef(name, params, body)

    def arguments(self):
        self.eat('LPAREN')
        args = []
        if not self.match('RPAREN'):
            args.append(self.expression())
            while self.match('COMMA'):
                self.eat('COMMA')
                args.append(self.expression())
        self.eat('RPAREN')
        return args

    def block(self):
        self.eat('LBRACE')
        statements = []
        while not self.match('RBRACE'):
            statements.append(self.statement())
        self.eat('RBRACE')
        return Block(statements)

    def expression(self):
        return self.binary_op(self.term, ['COMPARE'])

    def term(self):
        return self.binary_op(self.factor, ['OP'])

    def factor(self):
        tok_kind, value = self.current()
        if tok_kind == 'NUMBER':
            self.eat('NUMBER')
            return Number(value)
        elif tok_kind == 'STRING':
            self.eat('STRING')
            return String(value)
        elif tok_kind == 'ID':
            name = self.eat('ID')
            if self.match('LPAREN'):
                args = self.arguments()
                return FunctionCall(name, args)
            return Var(name)
        elif tok_kind == 'LPAREN':
            self.eat('LPAREN')
            expr = self.expression()
            self.eat('RPAREN')
            return expr
        else:
            raise ParserError(f"Unexpected token in expression: {tok_kind}")

    def binary_op(self, subparser, kinds):
        node = subparser()
        while self.match(*kinds):
            op = self.eat(self.current()[0])
            right = subparser()
            node = BinOp(node, op, right)
        return node
