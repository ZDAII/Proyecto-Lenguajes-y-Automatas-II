// Elementos del DOM
const runBtn = document.getElementById("runBtn");
const clearBtn = document.getElementById("clearBtn");
const outputEl = document.getElementById("output");
const historyEl = document.getElementById("history");

// Inicializar CodeMirror
const editor = CodeMirror.fromTextArea(document.getElementById("code"), {
  lineNumbers: true,
  mode: "python",
  theme: "default",
  indentUnit: 4,
  matchBrackets: true,
  lineWrapping: true,      // wrap de líneas largas
  viewportMargin: Infinity  // para que se adapte la altura automáticamente
});

// Historial de ejecuciones
let history = [];

// Definir lenguaje Pyra en Prism
Prism.languages.pyra = {
  'comment': /\/\/.*|\/\*[\s\S]*?\*\//,
  'string': { pattern: /(["'])(?:\\.|(?!\1)[^\\\n])*\1/, greedy: true },
  'keyword': /\b(var|let|const|def|if|else|elif|for|while|break|continue|return|true|false|int|float|string|bool|print)\b/,
  'boolean': /\b(true|false)\b/,
  'number': /\b\d+(\.\d+)?([eE][+-]?\d+)?\b/,
  'operator': /[+\-*/%]=?|==|!=|<=?|>=?|&&|\|\||!|\*\*/,
  'punctuation': /[{}[\];(),.:]/,
  'function': /\b[a-zA-Z_][a-zA-Z0-9_]*(?=\()/,
  'variable': /\b[a-zA-Z_][a-zA-Z0-9_]*\b/
};

// Función para mostrar salida resaltada
function showOutput(data) {
  if(data.status === "ok") {
    const codeStr = data.output.join("\n");
    outputEl.innerHTML = Prism.highlight(codeStr, Prism.languages.pyra, 'pyra');
  } else {
    outputEl.textContent = `Error: ${data.error || "Desconocido"}`;
  }
}

// Función para actualizar historial con resaltado
function updateHistory(code, data) {
  history.push({ code, result: data });
  historyEl.innerHTML = history.map((h,i) => `
    <pre class="language-pyra"><b>Ejecución ${i+1}:</b>\n${Prism.highlight(h.code, Prism.languages.pyra, 'pyra')}\nSalida:\n${h.result.output.join("\n") || h.result.error}</pre>
  `).join("<hr>");
}

// Ejecutar código
runBtn.addEventListener("click", async () => {
  const code = editor.getValue();
  outputEl.textContent = "Ejecutando...";
  try {
    const response = await fetch("http://localhost:8000/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code, timeout: 2, max_steps: 10000 })
    });
    const text = await response.text();
    console.log("Respuesta cruda del servidor:", text);
    let data;
    try {
      data = JSON.parse(text);
    } catch(e) {
      data = {status:"error", output:[], error:text || e.message};
    }

    showOutput(data);
    updateHistory(code, data);

  } catch(err) {
    outputEl.textContent = "Error de conexión: " + err.message;
  }
});

// Limpiar salida
clearBtn.addEventListener("click", () => {
  outputEl.textContent = "";
});
