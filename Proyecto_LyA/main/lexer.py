# lexer.py
from ast_nodes import *
import sys
import re
import ply.lex as lex


reserved = {
    'if': 'IF', 'else': 'ELSE', 'elif': 'ELIF', 'for': 'FOR', 'while': 'WHILE',
    'break': 'BREAK', 'continue': 'CONTINUE', 'return': 'RETURN',
    'var': 'VAR', 'let': 'LET', 'const': 'CONST', 'def': 'DEF',
    'true': 'TRUE', 'false': 'FALSE',
    'int': 'INTTYPE', 'float': 'FLOATTYPE', 'string': 'STRINGTYPE', 'bool': 'BOOLEANTYPE'
}

tokens = [
    'ID', 'NUMBER', 'STRING',
    'PLUS','MINUS','TIMES','DIV','MOD','POW',
    'INCR','DECR','PLUSEQ','MINUSEQ','TIMESEQ','DIVEQ',
    'ASSIGN','EQ','NEQ','LT','GT','LE','GE',
    'AND','OR','NOT',
    'LPAREN','RPAREN','LBRACE','RBRACE','LBRACKET','RBRACKET',
    'SEMI','COMMA','DOT','COLON','ARROW'
] + list(set(reserved.values()))

t_PLUS    = r'\+'
t_MINUS   = r'-'
t_TIMES   = r'\*'
t_DIV     = r'/'
t_MOD     = r'%'
t_POW     = r'\*\*'
t_INCR    = r'\+\+'
t_DECR    = r'--'
t_PLUSEQ  = r'\+='
t_MINUSEQ = r'-='
t_TIMESEQ = r'\*='
t_DIVEQ   = r'/='

t_ASSIGN  = r'='
t_EQ      = r'=='
t_NEQ     = r'!='
t_LE      = r'<='
t_GE      = r'>='
t_LT      = r'<'
t_GT      = r'>'

t_AND     = r'&&'
t_OR      = r'\|\|'
t_NOT     = r'!'

t_LPAREN  = r'\('
t_RPAREN  = r'\)'
t_LBRACE  = r'\{'
t_RBRACE  = r'\}'
t_LBRACKET= r'\['
t_RBRACKET= r'\]'
t_SEMI    = r';'
t_COMMA   = r','
t_DOT     = r'\.'
t_COLON   = r':'
t_ARROW   = r'->'

t_STRING = r'(\"([^\\\n]|(\\.))*\"|\'([^\\\n]|(\\.))*\')'

def t_NUMBER(t):
    r'\d+(\.\d+)?([eE][+-]?\d+)?'
    txt = t.value
    if re.match(r'^\d+$', txt):
        t.value = int(txt)
    else:
        t.value = float(txt)
    return t

def t_ID(t):
    r'[A-Za-z_][A-Za-z0-9_]*'
    low = t.value.lower()
    if low in reserved:
        t.type = reserved[low]
    else:
        t.type = 'ID'
    return t

def t_COMMENT_SINGLELINE(t):
    r'//[^\n]*'
    pass

def t_COMMENT_MULTILINE(t):
    r'/\*(.|\n)*?\*/'
    t.lexer.lineno += t.value.count('\n')
    pass

t_ignore = ' \t\r'

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

def t_error(t):
    print(f"[LEX ERROR] Línea {t.lineno}: carácter ilegal '{t.value[0]}'")
    t.lexer.skip(1)

def make_lexer():
    return lex.lex(module=sys.modules[__name__], reflags=re.UNICODE)

lexer = make_lexer()
