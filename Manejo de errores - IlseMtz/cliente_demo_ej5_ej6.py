#Cliente de DEMOSTRACION para los ejercicios 5 y 6.
import socket
import struct

HOST, PUERTO = "127.0.0.1", 5000


def pedir(apodo):
    with socket.create_connection((HOST, PUERTO), timeout=5) as s:
        s.sendall(f"TURNO>{apodo}\n".encode())
        return s.recv(1024).decode().strip()


def cliente_malo():
    s = socket.create_connection((HOST, PUERTO), timeout=5)
    for basura in (b"\xff\xfe\xfa\n", b"HOLA MUNDO\n", b"TURNO>\n"):
        s.sendall(basura)
        print("  basura ->", s.recv(1024).decode().strip())
    # cerrar con RST (SO_LINGER 0) para provocar ConnectionResetError en el servidor
    s.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
    s.sendall(b"TURNO>Fantasma")   # sin \n: queda incompleto
    s.close()


print("Cliente malicioso:")
cliente_malo()
print("Clientes legítimos:")
print("  Ana  ->", pedir("Ana"))
print("  Beto ->", pedir("Beto"))
