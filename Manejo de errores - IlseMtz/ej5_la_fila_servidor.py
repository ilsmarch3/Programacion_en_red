#Ejercicio 5 - LA FILA tolerante a fallos (extension de la Practica 6).
import socket
import threading

PUERTO = 5000
MAX_LINEA = 4096           # evita que un cliente llene la memoria sin mandar "\n"

lock = threading.Lock()
siguiente_turno = 1

def asignar_turno():
    """Devuelve un turno unico (seccion critica protegida con Lock)."""
    global siguiente_turno
    with lock:
        turno = siguiente_turno
        siguiente_turno += 1
    return turno

def procesar_linea(crudo, direccion):
    """Valida una linea (bytes) y devuelve la respuesta (str) para el cliente."""
    try:
        linea = crudo.decode("utf-8").strip()
    except UnicodeDecodeError:
        print(f"[ERROR] {direccion}: bytes que no son UTF-8 válido")
        return "ERROR>codificacion"

    if not linea.startswith("TURNO>"):
        print(f"[ERROR] {direccion}: mensaje fuera de protocolo: {linea[:50]!r}")
        return "ERROR>protocolo"

    apodo = linea[len("TURNO>"):].strip()
    if not apodo:
        print(f"[ERROR] {direccion}: TURNO> sin apodo")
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
                    print(f"[ERROR] {direccion}: línea demasiado larga, se descarta")
                    buffer = b""
    except ConnectionResetError:
        print(f"[ERROR] {direccion}: conexión reiniciada por el cliente")
    except BrokenPipeError:
        print(f"[ERROR] {direccion}: no se pudo enviar, el cliente ya cerró")
    except TimeoutError:
        print(f"[ERROR] {direccion}: tiempo agotado")
    except OSError as e:
        print(f"[ERROR] {direccion}: error de red: {e}")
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
    print(f"LA FILA escuchando en el puerto {PUERTO}")
    try:
        while True:
            try:
                conexion, direccion = servidor.accept()
            except OSError as e:                 # fallo puntual al aceptar
                print(f"[ERROR] accept(): {e}")
                continue
            threading.Thread(target=atender_cliente,
                             args=(conexion, direccion), daemon=True).start()
    except KeyboardInterrupt:
        print("\nServidor detenido por el usuario")
    finally:
        servidor.close()

main()