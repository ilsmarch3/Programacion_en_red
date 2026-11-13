#Servidor UDP de PRUEBA para el ejercicio 4
import socket

PUERTO = 5001
ENFILA = 7  # valor de ejemplo

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    s.bind(("0.0.0.0", PUERTO))
    print(f"Servidor UDP de prueba en el puerto {PUERTO}")
    try:
        while True:
            datos, origen = s.recvfrom(1024)
            try:
                texto = datos.decode("utf-8").strip()
            except UnicodeDecodeError:
                print(f"Datagrama inválido de {origen}")
                continue
            respuesta = f"EN_FILA>{ENFILA}" if texto == "CUANTOS" else "ERROR>comando"
            s.sendto((respuesta + "\n").encode("utf-8"), origen)
    except KeyboardInterrupt:
        print("\nServidor detenido")
