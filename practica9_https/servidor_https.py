"""Practica 9, ejercicio 3 - Servidor HTTPS minimo.

Es el programa de la guia con UN cambio de seguridad: SimpleHTTPRequestHandler
publica todos los archivos de la carpeta que se le indique, y por defecto es la
carpeta actual, donde estan llave.pem y certificado.pem. Para no exponer la
llave privada, aqui solo se publica la subcarpeta "publico".
"""
import functools
import http.server
import ssl

PUERTO = 8443
CARPETA_PUBLICA = "publico"

manejador = functools.partial(http.server.SimpleHTTPRequestHandler,
                              directory=CARPETA_PUBLICA)
servidor = http.server.HTTPServer(("localhost", PUERTO), manejador)

contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
try:
    contexto.load_cert_chain("certificado.pem", "llave.pem")
except (FileNotFoundError, ssl.SSLError) as error:
    print(f"No se pudo cargar certificado.pem / llave.pem ({error}).")
    print("Genera los archivos con: bash generar_certificado.sh")
    raise SystemExit(1)

# TLS es una capa por debajo de HTTP: se "envuelve" el socket del servidor y el
# resto del programa no cambia.
servidor.socket = contexto.wrap_socket(servidor.socket, server_side=True)
print(f"Servidor HTTPS en https://localhost:{PUERTO}  (sirviendo ./{CARPETA_PUBLICA})")
try:
    servidor.serve_forever()
except KeyboardInterrupt:
    print("\nServidor detenido por el usuario")
finally:
    servidor.server_close()
