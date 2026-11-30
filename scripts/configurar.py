"""Crea un entorno local, instala dependencias y prepara SQLite."""
import os
from pathlib import Path
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent.parent
ENV = ROOT / ".venv"
PYTHON = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

def run(*args):
    subprocess.run([str(x) for x in args], cwd=ROOT, check=True)

def main():
    if sys.version_info[:2] != (3, 12) or sys.maxsize <= 2**32:
        raise RuntimeError("Esta version con IA requiere Python 3.12 de 64 bits. Consulta docs/INSTALACION.md.")
    if not PYTHON.exists():
        print("1/4 Creando el entorno virtual del proyecto...", flush=True)
        venv.EnvBuilder(with_pip=True).create(ENV)
    else:
        print("1/4 Usando el entorno virtual existente.", flush=True)
    print("2/4 Instalando las dependencias del proyecto...", flush=True)
    command = [PYTHON, "-m", "pip", "install", "--disable-pip-version-check"]
    if list((ROOT / "wheelhouse").glob("*.whl")):
        command += ["--no-index", "--find-links", ROOT / "wheelhouse"]
    run(*command, "-r", ROOT / "requirements.txt")
    print("3/4 Preparando la base de datos...", flush=True)
    run(PYTHON, "manage.py", "migrate", "--noinput")
    run(PYTHON, "manage.py", "crear_cuentas_prueba")
    print("4/4 Verificando la aplicacion...", flush=True)
    run(PYTHON, "-m", "pip", "check")
    run(PYTHON, "manage.py", "check")
    run(PYTHON, "manage.py", "shell", "--verbosity", "0", "-c",
        "from gestantes.ia import informe_para_web\n"
        "if not informe_para_web()['disponible']:\n"
        "    raise SystemExit('Los cuatro modelos no pudieron cargarse. Revisa modelos_ia y wheelhouse.')\n"
        "print('Cuatro modelos de IA verificados.')")
    print("\nListo. En Windows abre iniciar.bat: elegira un puerto disponible y abrira la pagina.", flush=True)

if __name__ == "__main__":
    try:
        main()
    except (subprocess.CalledProcessError, OSError, RuntimeError) as error:
        print(f"\nNo se completo la configuracion: {error}", file=sys.stderr)
        print("Consulta docs/INSTALACION.md y docs/TRASLADAR_A_OTRA_PC.md.", file=sys.stderr)
        sys.exit(1)
