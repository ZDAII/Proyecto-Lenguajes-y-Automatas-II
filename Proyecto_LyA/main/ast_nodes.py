# ast_nodes.py
from dataclasses import dataclass
from typing import Any, List, Optional

# Nodo base
@dataclass
class Node:
    pass

# Programa principal: lista de sentencias
@dataclass
class Program(Node):
    statements: List[Node]

# Bloques de código (por ejemplo, dentro de if o while)
@dataclass
class Block(Node):
    statements: List[Node]

# Declaración de variable (var x = 10;)
@dataclass
class VarDecl(Node):
    name: str
    value: Optional[Node]

# Asignación (x = 5;)
@dataclass
class Assignment(Node):
    name: str
    value: Node

# Expresiones sueltas (x + y;)
@dataclass
class ExprStmt(Node):
    expr: Node

# Operadores binarios (+, -, *, /, etc.)
@dataclass
class BinaryOp(Node):
    op: str
    left: Node
    right: Node

# Operadores unarios (-x, !y)
@dataclass
class UnaryOp(Node):
    op: str
    operand: Node

# Literales numéricos
@dataclass
class Number(Node):
    value: Any

# Literales de cadena
@dataclass
class String(Node):
    value: str

# Identificadores (nombres de variables)
@dataclass
class Identifier(Node):
    name: str

# Sentencia if / else
@dataclass
class IfStmt(Node):
    condition: Node
    then_branch: Node
    else_branch: Optional[Node]

# Sentencia while
@dataclass
class WhileStmt(Node):
    condition: Node
    body: Node

# Llamada a función
@dataclass
class FuncCall(Node):
    name: str
    args: List[Node]