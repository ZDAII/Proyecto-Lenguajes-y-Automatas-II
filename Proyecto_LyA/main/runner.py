import multiprocessing as mp
import traceback
import sys
import json
import os
import time
from typing import Tuple, Dict, Any, Optional

# Ajusta estos imports al nombre real de tus módulos
# parser.parse debe devolver el AST u objeto que interpreter.run_source maneje.
from parser import parse
from interpreter import Runtime, Environment, eval_node
from ast_nodes import Program, Block, VarDecl, Assignment, ExprStmt

def _worker_run(source_text: str, max_steps: Optional[int], q: mp.Queue):
    try:
        # parse
        ast = parse(source_text)
        rt = Runtime(max_steps=max_steps)
        env = Environment()
        # execute
        eval_node(ast, env, rt)
        result = {
            'status': 'ok',
            'output': rt.output,
            'env': env.vars,
            'steps': rt.step_count
        }
        print("Resultado generado:", result)
        q.put(result)
    except Exception as e:
        tb = traceback.format_exc()
        q.put({"status": "error", "output": [], "error": str(e), "steps": 0})

class ExecutionEnvironment:
    def __init__(self, max_steps: Optional[int] = 100000, memory_limit_bytes: Optional[int] = None):
        self.max_steps = max_steps
        self.memory_limit_bytes = memory_limit_bytes

    def run(self, source_text: str, timeout: float = 2.0) -> Dict[str, Any]:
        q = mp.Queue()
        p = mp.Process(target=_worker_run, args=(source_text, self.max_steps, q))
        p.start()
        p.join(timeout)
        if p.is_alive():
            p.terminate()
            p.join()
            return {'status': 'timeout', 'error': f'Execution exceeded {timeout} seconds'}
        if not q.empty():
            return q.get()
        else:
            return {'status': 'error', 'error': 'No result returned from worker'}

if __name__ == '__main__':
    env = ExecutionEnvironment(max_steps=10000)
    # Test 1: normal program
    sample_ok = '''
    var x = 10;
    var y = 2;
    x = x + y * 3;
    print(x);
    '''
    print("=== Test: Program normal ===")
    res = env.run(sample_ok, timeout=2.0)
    print(json.dumps(res, indent=2, ensure_ascii=False))

    # Test 2: infinite loop (should hit max_steps or timeout)
    sample_loop = '''
    var i = 0;
    while (1) {
        i = i + 1;
    }
    '''
    print("\n=== Test: Bucle infinito (timeout/steps) ===")
    res2 = env.run(sample_loop, timeout=1.0)
    print(json.dumps(res2, indent=2, ensure_ascii=False))
