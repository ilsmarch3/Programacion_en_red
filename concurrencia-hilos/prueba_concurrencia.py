#Practica 6 - Prueba de concurrencia (herramienta de verificacion)
import socket
import threading

PUERTO_TCP = 5000
PUERTO_UDP = 5001

candado = threading.Lock()
turnos_recibidos = []

def tomar_turno(ip, apodo, arranque):
    arranque.wait()                      # todos disparan a la vez
    with socket.create_connection((ip, PUERTO_TCP), timeout=5) as conexion:
        conexion.sendall(f"TURNO>{apodo}\n".encode("utf-8"))
        respuesta = conexion.recv(1024).decode("utf-8").strip()
    numero = int(respuesta.split(">", 1)[1])
    with candado:
        turnos_recibidos.append(numero)

def main():
    ip = input("IP del servidor [127.0.0.1]: ").strip() or "127.0.0.1"
    cantidad = int(input("Clientes simultáneos [20]: ").strip() or "20")

    arranque = threading.Event()
    hilos = [threading.Thread(target=tomar_turno, args=(ip, f"cli{i}", arranque))
             for i in range(1, cantidad + 1)]
    for hilo in hilos:
        hilo.start()
    arranque.set()
    for hilo in hilos:
        hilo.join()

    ordenados = sorted(turnos_recibidos)
    print(f"Turnos recibidos (ordenados): {ordenados}")
    sin_repetir = len(set(ordenados)) == len(ordenados)
    consecutivos = ordenados == list(range(ordenados[0], ordenados[0] + cantidad))
    print(f"Sin repetir: {sin_repetir} | Consecutivos: {consecutivos}")

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
        udp.settimeout(3)
        udp.sendto(b"CUANTOS", (ip, PUERTO_UDP))
        datos, _ = udp.recvfrom(1024)
    print(f"Consulta UDP: {datos.decode('utf-8').strip()}")

main()