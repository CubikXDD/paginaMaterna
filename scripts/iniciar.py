"""Inicia Materna en un puerto local disponible y abre la pagina cuando responde."""
import argparse
from pathlib import Path
import socket
import subprocess
import sys
import threading
from urllib.error import URLError
from urllib.request import urlopen
import webbrowser

ROOT = Path(__file__).resolve().parent.parent
HOST = "127.0.0.1"


def seleccionar_puerto(preferido=8000):
    """No interrumpe procesos existentes ni modifica reservas del sistema."""
    for port in dict.fromkeys((preferido, 8080, 8765, 0)):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
                listener.bind((HOST, port))
                return listener.getsockname()[1]
        except OSError:
            continue
    raise RuntimeError("Windows no permite abrir un puerto local disponible. Conserva el mensaje para revisar el equipo.")


def abrir_cuando_listo(url, process, stopped, abrir_navegador):
    for _ in range(100):
        if process.poll() is not None or stopped.is_set():
            return
        try:
            with urlopen(url, timeout=0.5) as response:
                ready = response.status == 200 and b"Materna" in response.read(16000)
            if ready:
                print(f"\nMATERNA ESTA LISTO: {url}", flush=True)
                if abrir_navegador:
                    try:
                        webbrowser.open(url)
                    except (OSError, webbrowser.Error):
                        print("Abre la direccion anterior en tu navegador.", flush=True)
                return
        except (OSError, URLError):
            pass
        stopped.wait(0.25)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--puerto", type=int, default=8000, help="Puerto preferido; si no esta disponible se elige otro.")
    parser.add_argument("--sin-navegador", action="store_true", help="Inicia la pagina sin abrir otra ventana del navegador.")
    args = parser.parse_args(argv)
    if not 1 <= args.puerto <= 65535:
        parser.error("El puerto debe estar entre 1 y 65535.")

    print("MATERNA - Registro de gestantes\n", flush=True)
    print("Preparando la base de datos...", flush=True)
    try:
        subprocess.run([sys.executable, "manage.py", "migrate", "--noinput"], cwd=ROOT, check=True)
        subprocess.run([sys.executable, "manage.py", "crear_cuentas_prueba"], cwd=ROOT, check=True)
        port = seleccionar_puerto(args.puerto)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"\nNo se pudo preparar el proyecto: {error}", file=sys.stderr, flush=True)
        print("Si falta alguna dependencia, ejecuta configurar.bat.", file=sys.stderr, flush=True)
        return 1

    url = f"http://{HOST}:{port}/"
    if port != args.puerto:
        print(f"\nEl puerto {args.puerto} no esta disponible. Se usara el {port}.", flush=True)
    print(f"Direccion de la pagina: {url}", flush=True)
    print("Conserva esta ventana abierta. Ctrl+C detiene Materna.\n", flush=True)
    process = None
    stopped = threading.Event()
    try:
        process = subprocess.Popen([sys.executable, "-u", "manage.py", "runserver", f"{HOST}:{port}", "--noreload"], cwd=ROOT)
        threading.Thread(target=abrir_cuando_listo, args=(url, process, stopped, not args.sin_navegador), daemon=True).start()
        return process.wait()
    except KeyboardInterrupt:
        print("\nCerrando Materna...", flush=True)
        return 0
    except OSError as error:
        print(f"No se pudo iniciar Django: {error}", file=sys.stderr, flush=True)
        return 1
    finally:
        stopped.set()
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    sys.exit(main())
