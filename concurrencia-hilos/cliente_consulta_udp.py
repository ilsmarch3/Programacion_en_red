"""Practica 6 - Cliente UDP: consulta cuantos turnos van asignados."""
import socket

PUERTO_UDP = 5001

def main():
    ip = input("IP del servidor [127.0.0.1]: ").strip() or "127.0.0.1"
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as cliente:
            # UDP no retransmite: sin timeout, un datagrama perdido bloquearia
            # el programa para siempre.
            cliente.settimeout(3)
            cliente.sendto("CUANTOS".encode("utf-8"), (ip, PUERTO_UDP))
            datos, _ = cliente.recvfrom(1024)
            respuesta = datos.decode("utf-8").strip()
            print(f"Servidor responde: {respuesta}")
            if respuesta.startswith("van>"):
                print(f"Turnos asignados hasta ahora: {respuesta.split('>', 1)[1]}")
    except socket.gaierror:
        print(f"La dirección '{ip}' no es válida")
    except TimeoutError:
        print("El servidor no respondió (datagrama perdido o servidor apagado)")
    except (ConnectionResetError, ConnectionRefusedError):
        print("El servidor no está disponible")
    except OSError as error:
        print(f"Error de red: {error}")

main()
