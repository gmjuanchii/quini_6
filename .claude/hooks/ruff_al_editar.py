"""Hook PostToolUse de Claude Code: ``ruff check`` del archivo de Python recién editado.

Lee de la entrada estándar el JSON del hook. Si el archivo editado es ``.py`` y ruff encuentra
problemas, los escribe en la salida de error y termina con 2: Claude Code se los muestra al agente
para que los corrija en el momento. Respeta las exclusiones de ``pyproject.toml``
(``--force-exclude``). Si no encuentra ruff, no hace nada: el hook nunca bloquea por el entorno.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def ubicar_ruff(raiz: Path) -> str | None:
    for candidato in (raiz / ".venv/Scripts/ruff.exe", raiz / ".venv/bin/ruff"):
        if candidato.is_file():
            return str(candidato)
    return shutil.which("ruff")


def main() -> int:
    try:
        datos = json.load(sys.stdin)
    except ValueError:
        return 0
    archivo = (datos.get("tool_input") or {}).get("file_path") or ""
    if not archivo.endswith(".py"):
        return 0
    raiz = Path(os.environ.get("CLAUDE_PROJECT_DIR") or datos.get("cwd") or ".")
    ruff = ubicar_ruff(raiz)
    if ruff is None or not Path(archivo).is_file():
        return 0
    resultado = subprocess.run(
        [ruff, "check", "--force-exclude", "--output-format", "concise", archivo],
        cwd=raiz,
        capture_output=True,
        text=True,
    )
    if resultado.returncode == 0:
        return 0
    sys.stderr.reconfigure(encoding="utf-8")  # en Windows la consola no es UTF-8
    print(f"ruff encontró problemas en {archivo}:\n{resultado.stdout}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
