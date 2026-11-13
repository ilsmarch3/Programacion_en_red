"""Practica 6 - Cliente TCP: toma un turno en LA FILA."""
import socket

PUERTO_TCP = 5000

def main():
    ip = input("IP del servidor [127.0.0.1]: ").strip() or "127.0.0.1"
    apodo = input("Tu apodo: ").strip()
    if not apodo:
        print("El apodo no puede estar vacío")
        return

    try:
        with socket.create_connection((ip, PUERTO_TCP), timeout=5) as conexion:
            conexion.sendall(f"TURNO>{apodo}\n".encode("utf-8"))

            # Se lee hasta completar una linea (framing con "\n").
            buffer = ""
            while "\n" not in buffer:
                datos = conexion.recv(1024)
                if not datos:
                    print("El servidor cerró la conexión sin responder")
                    return
                buffer += datos.decode("utf-8")
            respuesta = buffer.split("\n", 1)[0]
            print(f"Servidor responde: {respuesta}")

            if respuesta.startswith("turno>"):
                print(f"Tu turno es el {respuesta.split('>', 1)[1]}")
    except socket.gaierror:
        print(f"La dirección '{ip}' no es válida")
    except ConnectionRefusedError:
        print("El servidor no está disponible (conexión rechazada)")
    except TimeoutError:
        print("El servidor no respondió a tiempo")
    except ConnectionResetError:
        print("El servidor cerró la conexión inesperadamente")
    except OSError as error:
        print(f"Error de red: {error}")

main()