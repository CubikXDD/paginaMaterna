"""Crea un ZIP transportable; permite incluir una copia coherente de SQLite."""
import argparse
import json
import os
from hashlib import sha256
from contextlib import closing
from datetime import datetime
from pathlib import Path
import sqlite3
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent.parent
EXCLUDED = {".venv", ".git", ".agents", ".codex", ".qa", "__pycache__", "datos", "entregables", ".pytest_cache", "experimentos_ia"}
WEB_PATHS = {"aprendizaje", "gestantes", "materna", "modelos_ia", "static", "templates", "manage.py", "requirements.txt"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--con-registros", action="store_true", help="Incluye una copia de db.sqlite3 con sus registros. Sin esta opcion la PC destino crea una base nueva.")
    mode.add_argument("--para-web", action="store_true", help="Exporta el codigo y los modelos activos para actualizar la demo alojada.")
    args = parser.parse_args()
    destination = ROOT / "entregables"
    destination.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    model_manifest = ROOT / "modelos_ia" / "manifiesto.json"
    model_files = set()
    if model_manifest.exists():
        manifest = json.loads(model_manifest.read_text(encoding="utf-8"))
        model_files = {Path("modelos_ia") / item["archivo"] for item in manifest["modelos"]}
        for item in manifest["modelos"]:
            artifact = (ROOT / "modelos_ia" / item["archivo"]).resolve()
            if not artifact.is_relative_to((ROOT / "modelos_ia").resolve()) or not artifact.is_file():
                parser.error("Falta un artefacto de IA o su ruta no es valida.")
            if sha256(artifact.read_bytes()).hexdigest() != item["sha256"]:
                parser.error("Un artefacto de IA no coincide con su manifiesto.")
        model_files.add(Path("modelos_ia/manifiesto.json"))
        model_files.add(Path("modelos_ia/INFORME.md"))
        experiments = ROOT / "modelos_ia" / "experimentos.json"
        if experiments.exists() and "sha256" in manifest["protocolo"]:
            summary = json.loads(experiments.read_text(encoding="utf-8"))
            if summary["protocolo_sha256"] != manifest["protocolo"]["sha256"]:
                parser.error("El resumen multifuente no corresponde a los modelos activos.")
            model_files.add(Path("modelos_ia/experimentos.json"))
    else:
        parser.error("Falta modelos_ia/manifiesto.json. No se genera un paquete incompleto.")
    variant = "web" if args.para_web else "con-registros" if args.con_registros else "proyecto"
    output = destination / f"Materna-{variant}-{stamp}.zip"
    with tempfile.TemporaryDirectory() as temporary:
        backup = Path(temporary) / "db.sqlite3"
        if args.con_registros:
            if not (ROOT / "db.sqlite3").exists():
                parser.error("No existe db.sqlite3. Configura primero el proyecto.")
            with closing(sqlite3.connect(f"{(ROOT / 'db.sqlite3').as_uri()}?mode=ro", uri=True)) as source:
                with closing(sqlite3.connect(backup)) as target:
                    source.backup(target)
        with ZipFile(output, "w", ZIP_DEFLATED) as archive:
            # Poda antes de recorrer: los entornos de QA y las fuentes no forman
            # parte del paquete y pueden contener cientos de miles de archivos.
            files = []
            for directory, dirs, names in os.walk(ROOT):
                dirs[:] = sorted(d for d in dirs if d not in EXCLUDED)
                if args.para_web and Path(directory) == ROOT:
                    dirs[:] = [d for d in dirs if d in WEB_PATHS]
                files.extend(Path(directory) / name for name in sorted(names))
            for item in files:
                relative = item.relative_to(ROOT)
                if not item.is_file() or any(part in EXCLUDED for part in relative.parts):
                    continue
                if args.para_web and relative.parts[0] not in WEB_PATHS:
                    continue
                if relative.parts[0] == "modelos_ia" and relative not in model_files:
                    continue
                if item.name in (".django-secret", ".env", ".DS_Store") or item.suffix in (".pyc", ".pyo") or item.name.startswith("db.sqlite3"):
                    continue
                archive.write(item, Path("Materna") / relative)
            if args.con_registros:
                archive.write(backup, "Materna/db.sqlite3")
    print(f"ZIP creado: {output}")
    if args.para_web:
        print("Incluye codigo, Bootstrap local y los cuatro modelos activos.")
        print("Sigue docs/PYTHONANYWHERE.md para preparar la actualizacion.")
    else:
        print("Incluye codigo, documentacion, Bootstrap local y paquetes de instalacion.")
        print("En destino: extrae el ZIP, instala Python y ejecuta configurar.bat.")

if __name__ == "__main__":
    main()
