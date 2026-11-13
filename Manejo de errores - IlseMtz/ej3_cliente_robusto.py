#Ejercicio 3 - Cliente que nunca falla.
import socket
import sys

PUERTO = 5000

def main():
    try:
        ip = input("IP del servidor: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nEntrada cancelada")
        sys.exit(1)

    # --- conexion -------------------------------------------------------
    try:
        conexion = socket.create_connection((ip, PUERTO), timeout=5)
    except socket.gaierror:                       # antes que OSError (es subclase)
        print(f"La dirección '{ip}' no es válida o no se pudo resolver")
        sys.exit(1)
    except ConnectionRefusedError:
        print("El servidor no está disponible (conexión rechazada)")
        sys.exit(1)
    except TimeoutError:
        print("El servidor no respondió a tiempo al conectar")
        sys.exit(1)
    except OSError as e:                          # red inalcanzable, etc.
        print(f"No se pudo conectar: {e.strerror or e}")
        sys.exit(1)

    # --- conversacion ---------------------------------------------------
    with conexion:
        try:
            conexion.sendall("hola\n".encode("utf-8"))
            datos = conexion.recv(1024)
            if not datos:
                print("El servidor cerró la conexión sin responder")
                sys.exit(1)
            print(f"Servidor responde: {datos.decode('utf-8').strip()}")
        except TimeoutError:
            print("La respuesta nunca llegó (tiempo agotado)")
            sys.exit(1)
        except ConnectionResetError:
            print("El servidor cerró la conexión inesperadamente")
            sys.exit(1)
        except BrokenPipeError:
            print("No se pudo enviar: el servidor ya cerró la conexión")
            sys.exit(1)
        except UnicodeDecodeError:
            print("El servidor respondió con bytes que no son UTF-8")
            sys.exit(1)
        except OSError as e:
            print(f"Error de red durante la conversación: {e.strerror or e}")
            sys.exit(1)

main()