"""Comprobación sin instalar ni modificar programas del equipo."""
import argparse
import ctypes
import importlib.metadata
import importlib.util
import json
import platform
import shutil
import sqlite3
import sys
from pathlib import Path

def diagnostico():
    root = Path(__file__).resolve().parent.parent
    info = {
        "sistema": platform.platform(), "arquitectura": platform.machine(),
        "python": platform.python_version(), "ejecutable": sys.executable,
        "python_compatible": sys.version_info[:2] == (3, 12) and sys.maxsize > 2**32,
        "sqlite": sqlite3.sqlite_version,
        "venv_disponible": importlib.util.find_spec("venv") is not None,
        "pip_disponible": importlib.util.find_spec("pip") is not None,
        "espacio_libre_gb": round(shutil.disk_usage(root).free / 1024**3, 2),
    }
    try:
        info["django"] = importlib.metadata.version("Django")
    except importlib.metadata.PackageNotFoundError:
        info["django"] = "Pendiente de configurar el entorno del proyecto"
    if sys.platform == "win32":
        class Memory(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(name, ctypes.c_ulonglong) for name in ("total", "available", "page_total", "page_available", "virtual_total", "virtual_available", "extended")]
        memory = Memory()
        memory.length = ctypes.sizeof(Memory)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)):
            info["ram_total_gb"] = round(memory.total / 1024**3, 1)
    return info

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    info = diagnostico()
    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        print("VERIFICACION DEL EQUIPO PARA MATERNA\n")
        for key, value in info.items():
            print(f"{key}: {value}")
        print("\nSQLite viene incluido en este Python. No requiere instalacion separada.")
        print("No se necesitan Node.js, MySQL, XAMPP ni un servidor de base de datos.")
    sys.exit(0 if info["python_compatible"] and info["venv_disponible"] else 1)
