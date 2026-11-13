#Ejercicio 4 - Consulta UDP con reintentos y espera creciente.
import socket
import time

SERVIDOR = ("127.0.0.1", 5001)

def consultar(servidor, mensaje, reintentos=3):
    """Devuelve la respuesta (str) o None si se agotaron los intentos."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as cliente:
        cliente.settimeout(2)
        for intento in range(1, reintentos + 1):
            try:
                cliente.sendto((mensaje + "\n").encode("utf-8"), servidor)
                datos, _ = cliente.recvfrom(1024)
                return datos.decode("utf-8").strip()
            except (TimeoutError, ConnectionResetError, ConnectionRefusedError):
                # En Windows un puerto cerrado llega como ConnectionResetError
                espera = 2 ** (intento - 1)               # 1, 2, 4
                print(f"Intento {intento}: sin respuesta (espero {espera} s)")
                time.sleep(espera)
            except UnicodeDecodeError:
                print(f"Intento {intento}: respuesta con bytes inválidos, se descarta")
        return None


def main():
    respuesta = consultar(SERVIDOR, "CUANTOS")
    if respuesta:
        print(f"Respuesta de LA FILA: {respuesta}")
    else:
        print("El servidor no respondió tras 3 intentos")

main()