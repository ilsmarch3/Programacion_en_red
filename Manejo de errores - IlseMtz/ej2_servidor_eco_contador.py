#Ejercicio 2 - Servidor de eco con contador por cliente.
import socket
import threading

PUERTO = 5000

def atender_cliente(conexion, direccion):
    contador = 0                                   # uno por conexion/hilo
    try:
        with conexion:
            buffer = ""
            while True:
                datos = conexion.recv(1024)
                if not datos:
                    break
                buffer += datos.decode("utf-8")
                while "\n" in buffer:
                    linea, buffer = buffer.split("\n", 1)
                    contador += 1
                    conexion.sendall(f"{contador}>{linea}\n".encode("utf-8"))
    except ConnectionResetError:
        print(f"El cliente {direccion} se desconectó abruptamente")
    except BrokenPipeError:
        print(f"No se pudo enviar al cliente {direccion}")
    except UnicodeDecodeError:
        print(f"El cliente {direccion} envió bytes que no son UTF-8")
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
    print(f"Servidor de eco con contador en el puerto {PUERTO}")
    try:
        while True:
            conexion, direccion = servidor.accept()
            threading.Thread(target=atender_cliente,
                             args=(conexion, direccion), daemon=True).start()
    except KeyboardInterrupt:
        print("\nServidor detenido por el usuario")
    finally:
        servidor.close()

main()
