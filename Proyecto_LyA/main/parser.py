# parser.py
from dataclasses import dataclass
from typing import Any, List, Optional
from ast_nodes import *
from lexer import tokens, make_lexer
import ply.yacc as yacc

precedence = (
    ('left', 'OR'),
    ('left', 'AND'),
    ('left', 'EQ', 'NEQ'),
    ('left', 'LT', 'LE', 'GT', 'GE'),
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIV', 'MOD'),
    ('right', 'UMINUS', 'NOT'),
    ('right', 'POW'),
)

def p_program(p):
    "program : statements"
    p[0] = Program(p[1])

def p_statements_multi(p):
    "statements : statements statement"
    p[0] = p[1] + [p[2]]

def p_statements_single(p):
    "statements : statement"
    p[0] = [p[1]]

def p_statement_var_decl(p):
    """
    statement : VAR ID maybe_assign SEMI
              | LET ID maybe_assign SEMI
              | CONST ID maybe_assign SEMI
    """
    p[0] = VarDecl(p[2], p[3])

def p_maybe_assign(p):
    "maybe_assign : ASSIGN expression"
    p[0] = p[2]

def p_maybe_assign_empty(p):
    "maybe_assign : "
    p[0] = None

def p_statement_assignment(p):
    "statement : ID ASSIGN expression SEMI"
    p[0] = Assignment(p[1], p[3])

def p_statement_expr(p):
    "statement : expression SEMI"
    p[0] = ExprStmt(p[1])

def p_statement_block(p):
    "statement : LBRACE statements RBRACE"
    p[0] = Block(p[2])

def p_if_stmt_with_else(p):
    "statement : IF LPAREN expression RPAREN statement ELSE statement"
    p[0] = IfStmt(p[3], p[5], p[7])

def p_if_stmt_no_else(p):
    "statement : IF LPAREN expression RPAREN statement"
    p[0] = IfStmt(p[3], p[5], None)

def p_while_stmt(p):
    "statement : WHILE LPAREN expression RPAREN statement"
    p[0] = WhileStmt(p[3], p[5])

def p_expression_binop(p):
    """
    expression : expression PLUS expression
               | expression MINUS expression
               | expression TIMES expression
               | expression DIV expression
               | expression MOD expression
               | expression POW expression
               | expression EQ expression
               | expression NEQ expression
               | expression LT expression
               | expression LE expression
               | expression GT expression
               | expression GE expression
               | expression AND expression
               | expression OR expression
    """
    p[0] = BinaryOp(p[2], p[1], p[3])

def p_expression_unary(p):
    """
    expression : MINUS expression %prec UMINUS
               | NOT expression
    """
    p[0] = UnaryOp(p[1], p[2])

def p_expression_group(p):
    "expression : LPAREN expression RPAREN"
    p[0] = p[2]

def p_expression_number(p):
    "expression : NUMBER"
    p[0] = Number(p[1])

def p_expression_string(p):
    "expression : STRING"
    raw = p[1]
    p[0] = String(raw[1:-1])

def p_expression_id_call_or_var(p):
    """
    expression : ID LPAREN arglist RPAREN
               | ID
    """
    if len(p) == 5:
        p[0] = FuncCall(p[1], p[3])
    else:
        p[0] = Identifier(p[1])

def p_arglist_multi(p):
    "arglist : arglist COMMA expression"
    p[0] = p[1] + [p[3]]

def p_arglist_single(p):
    "arglist : expression"
    p[0] = [p[1]]

def p_arglist_empty(p):
    "arglist : "
    p[0] = []

def p_error(p):
    if p:
        print(f"[SYNTAX ERROR] token={p.type} value={p.value!r} line={p.lineno}")
    else:
        print("[SYNTAX ERROR] EOF")

parser = yacc.yacc(
    tabmodule='parsertab',
    outputdir=r'C:/Users/Usuario/Desktop/Proyecto_LyA/out'
)

def parse(source_text):
    lex = make_lexer()
    return parser.parse(source_text, lexer=lex)
