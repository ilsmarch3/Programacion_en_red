#Ejercicio 6 - Registro de errores en archivo (desafio).
import socket
import threading
import time

PUERTO = 5000
MAX_LINEA = 4096
ARCHIVO_LOG = "errores.log"

lock = threading.Lock()          # protege el contador de turnos
lock_log = threading.Lock()      # protege el archivo de log
siguiente_turno = 1

def registrar(direccion, descripcion):
    """Muestra el error en consola y lo agrega al archivo con fecha y hora."""
    marca = time.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(direccion, tuple):
        origen = f"({direccion[0]}, {direccion[1]})"
    else:
        origen = str(direccion)
    linea = f"{marca} {origen} {descripcion}"
    print(f"[ERROR] {linea}")
    try:
        with lock_log:                               # una linea completa a la vez
            with open(ARCHIVO_LOG, "a", encoding="utf-8") as f:
                f.write(linea + "\n")
    except OSError as e:                             # el log nunca tumba al servidor
        print(f"[AVISO] no se pudo escribir en {ARCHIVO_LOG}: {e}")

def asignar_turno():
    global siguiente_turno
    with lock:
        turno = siguiente_turno
        siguiente_turno += 1
    return turno

def procesar_linea(crudo, direccion):
    try:
        linea = crudo.decode("utf-8").strip()
    except UnicodeDecodeError:
        registrar(direccion, "bytes que no son UTF-8 válido")
        return "ERROR>codificacion"

    if not linea.startswith("TURNO>"):
        registrar(direccion, f"mensaje fuera de protocolo: {linea[:50]!r}")
        return "ERROR>protocolo"

    apodo = linea[len("TURNO>"):].strip()
    if not apodo:
        registrar(direccion, "TURNO> sin apodo")
        return "ERROR>apodo"

    turno = asignar_turno()
    print(f"[OK] {direccion} ({apodo}) recibe el turno {turno}")
    return f"TURNO>{turno}"

def atender_cliente(conexion, direccion):
    try:
        with conexion:
            buffer = b""
            while True:
                datos = conexion.recv(1024)
                if not datos:
                    break
                buffer += datos
                while b"\n" in buffer:
                    crudo, buffer = buffer.split(b"\n", 1)
                    respuesta = procesar_linea(crudo, direccion)
                    conexion.sendall((respuesta + "\n").encode("utf-8"))
                if len(buffer) > MAX_LINEA:
                    registrar(direccion, "línea demasiado larga, se descarta")
                    buffer = b""
    except ConnectionResetError:
        registrar(direccion, "conexión reiniciada por el cliente")
    except BrokenPipeError:
        registrar(direccion, "no se pudo enviar, el cliente ya cerró")
    except TimeoutError:
        registrar(direccion, "tiempo agotado")
    except OSError as e:
        registrar(direccion, f"error de red: {e}")
    finally:
        print(f"Conexión cerrada: {direccion}")

def main():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        servidor.bind(("0.0.0.0", PUERTO))
    except OSError:
        print(f"El puerto {PUERTO} está ocupado por otro proceso")
        return
    servidor.listen()
    print(f"LA FILA (con log) escuchando en el puerto {PUERTO}")
    try:
        while True:
            try:
                conexion, direccion = servidor.accept()
            except OSError as e:
                registrar("servidor", f"accept() falló: {e}")
                continue
            threading.Thread(target=atender_cliente,
                             args=(conexion, direccion), daemon=True).start()
    except KeyboardInterrupt:
        print("\nServidor detenido por el usuario")
    finally:
        servidor.close()

main()