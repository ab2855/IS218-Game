"""Prepare this project's Python environment for VS Code without activation."""
from pathlib import Path
import os
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
environment = root / ".venv"
python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if sys.version_info < (3, 12):
    raise SystemExit("PanicType needs Python 3.12 or newer.")
if not python.exists():
    subprocess.run([sys.executable, "-m", "venv", str(environment)], check=True)
subprocess.run([str(python), "-m", "pip", "install", "-r", str(root / "requirements.txt")], check=True)
print("PanicType environment ready. Run the game, then open http://127.0.0.1:4190.")
