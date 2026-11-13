#Ejercicio 1 - Hilos con nombres propios
import threading
import time

EQUIPO = [("Ana", 3), ("Beto", 5), ("Cora", 2)]

def saludar(nombre, veces):
    for i in range(1, veces + 1):
        print(f"Hola desde {nombre} ({i}/{veces})")
        time.sleep(0.3)  # para que la salida se entrelace

def main():
    hilos = []
    for nombre, veces in EQUIPO:               # ciclo 1: crear e iniciar
        hilo = threading.Thread(target=saludar, args=(nombre, veces), name=nombre)
        hilos.append(hilo)
        hilo.start()

    for hilo in hilos:                         # ciclo 2: esperar a todos
        hilo.join()

    print("Todos los hilos terminaron")        # siempre al final

main()
