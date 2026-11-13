#Practica 6 - Sistema de turnos LA FILA (servidor)
import socket
import threading
import time

PUERTO_TCP = 5000
PUERTO_UDP = 5001
PREFIJO_TURNO = "TURNO>"

# --- Estado compartido entre hilos ------------------------------------------
# Todos los hilos ven esta variable (comparten memoria). Por eso el acceso va
# siempre dentro de "with candado": sin el, dos hilos podrian leer el mismo
# valor y asignar el mismo turno (condicion de carrera).
candado = threading.Lock()
turnos_asignados = 0

def registrar(mensaje):
    """Imprime una linea con hora; ayuda a seguir lo que pasa en la demostracion."""
    marca = time.strftime("%H:%M:%S")
    print(f"[{marca}] {mensaje}")

def asignar_turno():
    """Incrementa el contador y devuelve el turno nuevo (seccion critica)."""
    global turnos_asignados
    with candado:
        turnos_asignados += 1
        turno = turnos_asignados
    return turno

def total_turnos():
    """Lee el contador con el mismo candado para obtener un valor consistente."""
    with candado:
        total = turnos_asignados
    return total

# --- TCP: un hilo por cliente --------------------------------------------------
def procesar_mensaje_tcp(linea, direccion):
    """Valida una linea recibida y devuelve la respuesta del protocolo."""
    if not linea.startswith(PREFIJO_TURNO):
        registrar(f"{direccion} mensaje no reconocido: {linea[:40]!r}")
        return "error>mensaje no reconocido"

    apodo = linea[len(PREFIJO_TURNO):].strip()
    if not apodo:
        registrar(f"{direccion} envio TURNO> sin apodo")
        return "error>falta el apodo"

    turno = asignar_turno()
    registrar(f"{direccion} '{apodo}' recibe el turno {turno}")
    return f"turno>{turno}"

def atender_cliente(conexion, direccion):
    """Atiende a un cliente TCP; sus errores solo terminan a este hilo."""
    try:
        with conexion:
            # TCP es un flujo de bytes: se acumula en un buffer y se extraen
            # mensajes completos usando "\n" como delimitador (framing).
            buffer = b""
            while True:
                datos = conexion.recv(1024)
                if not datos:               # bytes vacios: el cliente cerro
                    break
                buffer += datos
                while b"\n" in buffer:
                    crudo, buffer = buffer.split(b"\n", 1)
                    try:
                        linea = crudo.decode("utf-8").strip()
                        respuesta = procesar_mensaje_tcp(linea, direccion)
                    except UnicodeDecodeError:
                        registrar(f"{direccion} envio bytes que no son UTF-8")
                        respuesta = "error>codificacion invalida"
                    conexion.sendall((respuesta + "\n").encode("utf-8"))
    except ConnectionResetError:
        registrar(f"{direccion} se desconecto abruptamente")
    except BrokenPipeError:
        registrar(f"{direccion} cerro antes de recibir la respuesta")
    except OSError as error:
        registrar(f"{direccion} error de red: {error}")
    finally:
        registrar(f"Conexion cerrada: {direccion}")

def ciclo_tcp(servidor_tcp):
    """Hilo principal: solo acepta conexiones y delega cada una a un hilo."""
    while True:
        conexion, direccion = servidor_tcp.accept()
        hilo = threading.Thread(target=atender_cliente,
                                args=(conexion, direccion),
                                daemon=True)   # no impide cerrar el servidor
        hilo.start()

# --- UDP: ciclo de consultas -----------------------------------------------------
def ciclo_udp(servidor_udp):
    """Responde "CUANTOS" con el total de turnos; un datagrama = un mensaje."""
    while True:
        try:
            datos, direccion = servidor_udp.recvfrom(1024)
            consulta = datos.decode("utf-8").strip()
            if consulta == "CUANTOS":
                respuesta = f"van>{total_turnos()}"
            else:
                respuesta = "error>consulta no reconocida"
            servidor_udp.sendto((respuesta + "\n").encode("utf-8"), direccion)
        except UnicodeDecodeError:
            registrar("Datagrama UDP con bytes que no son UTF-8, descartado")
        except OSError as error:
            registrar(f"Error en el ciclo UDP: {error}")

def main():
    servidor_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Permite reiniciar el servidor sin esperar a que el SO libere el puerto.
    servidor_tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        servidor_tcp.bind(("0.0.0.0", PUERTO_TCP))   # 0.0.0.0: acepta desde la red
        servidor_udp.bind(("0.0.0.0", PUERTO_UDP))
    except OSError as error:
        print(f"No se pudo abrir un puerto (ocupado?): {error}")
        return
    servidor_tcp.listen()

    hilo_udp = threading.Thread(target=ciclo_udp, args=(servidor_udp,), daemon=True)
    hilo_udp.start()

    registrar(f"LA FILA lista: TCP {PUERTO_TCP} (turnos) y UDP {PUERTO_UDP} (consultas)")
    try:
        ciclo_tcp(servidor_tcp)
    except KeyboardInterrupt:
        registrar("Servidor detenido por el usuario")
    finally:
        servidor_tcp.close()
        servidor_udp.close()

main()
