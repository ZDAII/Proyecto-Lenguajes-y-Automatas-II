# interpreter.py  (fragmento a reemplazar / actualizar)
# Importante: conserva el resto de tu archivo igual; aquí mostramos las partes que cambian.

import math
from typing import Any, Optional
from dataclasses import dataclass
from ast_nodes import *

class BreakException(Exception): pass
class ContinueException(Exception): pass
class ReturnException(Exception):
    def __init__(self, value): self.value = value

class Environment:
    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent
    def declare(self, name, value): self.vars[name] = value
    def assign(self, name, value):
        env = self
        while env:
            if name in env.vars:
                env.vars[name] = value
                return
            env = env.parent
        self.vars[name] = value
    def get(self, name):
        env = self
        while env:
            if name in env.vars:
                return env.vars[name]
            env = env.parent
        raise NameError(f"Variable no definida: {name}")

class Runtime:
    def __init__(self, max_steps: Optional[int] = None):
        self.output = []
        self.builtins = {
            'print': self._builtin_print,
            'int': int,
            'float': float,
            'str': str,
            'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'sqrt': math.sqrt, 'pow': math.pow
        }
        self.step_count = 0
        self.max_steps = max_steps

    def _builtin_print(self, *args):
        s = ' '.join(str(a) for a in args)
        self.output.append(s)
        return None

    def _tick(self):
        if self.max_steps is None:
            return
        self.step_count += 1
        if self.step_count > self.max_steps:
            raise RuntimeError("Límite de pasos de ejecución excedido")

# En eval_node: añade una llamada a rt._tick() al inicio de cada ramo de evaluación.
# Aquí doy la función completa con esas llamadas:

def eval_node(node, env: Environment, rt: Runtime):
    if node is None:
        return None
    rt._tick()

    if isinstance(node, Program):
        result = None
        for s in node.statements:
            result = eval_node(s, env, rt)
        return result

    if isinstance(node, Block):
        local_env = Environment(parent=env)
        res = None
        for s in node.statements:
            res = eval_node(s, local_env, rt)
        return res

    if isinstance(node, VarDecl):
        val = eval_node(node.value, env, rt) if node.value is not None else None
        env.declare(node.name, val)
        return None

    if isinstance(node, Assignment):
        val = eval_node(node.value, env, rt)
        env.assign(node.name, val)
        return val

    if isinstance(node, ExprStmt):
        return eval_node(node.expr, env, rt)

    if isinstance(node, Number):
        return node.value

    if isinstance(node, String):
        return node.value

    if isinstance(node, Identifier):
        return env.get(node.name)

    if isinstance(node, UnaryOp):
        operand = eval_node(node.operand, env, rt)
        if node.op == '-':
            return -operand
        if node.op == '!':
            return not bool(operand)
        return None

    if isinstance(node, BinaryOp):
        left = eval_node(node.left, env, rt)
        if node.op == '&&':
            return bool(left) and bool(eval_node(node.right, env, rt))
        if node.op == '||':
            return bool(left) or bool(eval_node(node.right, env, rt))
        right = eval_node(node.right, env, rt)

        if node.op == '+': return left + right
        if node.op == '-': return left - right
        if node.op == '*': return left * right
        if node.op == '/': return left / right
        if node.op == '%': return left % right
        if node.op in ('**','POW','^'): return left ** right

        if node.op == '==': return left == right
        if node.op == '!=' or node.op == 'NEQ': return left != right
        if node.op == '<': return left < right
        if node.op == '<=': return left <= right
        if node.op == '>': return left > right
        if node.op == '>=': return left >= right

        if node.op == 'and': return bool(left) and bool(right)
        if node.op == 'or': return bool(left) or bool(right)

        raise RuntimeError(f"Operador desconocido en BinaryOp: {node.op}")

    if isinstance(node, IfStmt):
        cond = eval_node(node.condition, env, rt)
        if cond:
            return eval_node(node.then_branch, env, rt)
        else:
            return eval_node(node.else_branch, env, rt)

    if isinstance(node, WhileStmt):
        res = None
        while True:
            cond = eval_node(node.condition, env, rt)
            if not cond:
                break
            try:
                res = eval_node(node.body, env, rt)
            except BreakException:
                break
            except ContinueException:
                continue
        return res

    if isinstance(node, FuncCall):
        name = node.name
        args = [eval_node(a, env, rt) for a in node.args]
        if name in rt.builtins:
            fn = rt.builtins[name]
            return fn(*args)
        obj = env.get(name)
        if callable(obj):
            return obj(*args)
        raise RuntimeError(f"Función no definida o no invocable: {name}")

    raise RuntimeError(f"Node no manejado en eval_node: {type(node).__name__}")
