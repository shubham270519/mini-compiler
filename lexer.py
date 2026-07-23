import re

TOKEN_TYPES = [
    ('NUMBER',     r'\d+'),
    ('STRING',     r'"([^"\\]|\\.)*"'),           
    ('KEYWORD',    r'\b(let|print|if|else|while|fn)\b'),
    ('ID',         r'[a-zA-Z_]\w*'),
    ('COMPARE',    r'==|!=|<=|>=|<|>'),            
    ('ASSIGN',     r'='),
    ('COMMA',      r','),                         
    ('SEMICOLON',  r';'),
    ('LPAREN',     r'\('),
    ('RPAREN',     r'\)'),
    ('LBRACE',     r'\{'),
    ('RBRACE',     r'\}'),
    ('OP',         r'[+\-*/]'),                   
    ('WHITESPACE', r'[ \t\r\n]+'),
]

token_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_TYPES)

def tokenize(code: str):
    """Turn source code into a list of (TOKEN_KIND, lexeme)"""
    tokens = []
    for match in re.finditer(token_regex, code):
        kind = match.lastgroup
        value = match.group()
        if kind == 'WHITESPACE':
            continue
        if kind == 'KEYWORD':
            kind = value.upper()                   
        tokens.append((kind, value))
    return tokens
