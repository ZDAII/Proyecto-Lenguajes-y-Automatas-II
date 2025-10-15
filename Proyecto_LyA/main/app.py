from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
import os

from runner import ExecutionEnvironment

app = FastAPI(title="Pyra Interpreter API")

# CORS por seguridad (aunque frontend esté en el mismo contenedor)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir la carpeta web
app.mount("/web", StaticFiles(directory="web"), name="web")

# Modelo de request
class CodeRequest(BaseModel):
    code: str
    timeout: Optional[float] = 2.0
    max_steps: Optional[int] = 100000

# Entorno de ejecución
env = ExecutionEnvironment()

@app.post("/run")
def run_code(req: CodeRequest):
    try:
        result = env.run(req.code, timeout=req.timeout)
        # Garantizar siempre salida JSON
        return {
            "status": result.get("status", "error"),
            "output": result.get("output", []),
            "error": result.get("error", None),
            "steps": result.get("steps", 0)
        }
    except Exception as e:
        return {
            "status": "error",
            "output": [],
            "error": str(e),
            "steps": 0
        }

@app.get("/")
def root():
    return FileResponse("web/index.html")
