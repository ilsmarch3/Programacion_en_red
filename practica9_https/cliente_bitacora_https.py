"""Practica 9, ejercicio 6 - Cliente en Python para la bitacora sobre HTTPS.

Prueba cuatro formas de conectarse y muestra que pasa en cada una:
  1. verify="certificado.pem"  -> forma correcta (cifrado + identidad verificada)
  2. verify por defecto        -> falla: el certificado es autofirmado
  3. verify=False              -> funciona, pero equivale a curl -k (MALA PRACTICA)
  4. http:// contra puerto TLS -> falla: HTTP plano contra un puerto HTTPS
"""
import requests

BASE = "https://localhost:8443"
CERTIFICADO = "certificado.pem"


def intentar(titulo, funcion):
    print(f"\n=== {titulo} ===")
    try:
        r = funcion()
        print(f"-> {r.status_code} {r.json() if r.content else '(sin cuerpo)'}")
    except requests.exceptions.SSLError as error:
        print("-> SSLError: no se pudo verificar la identidad del servidor")
        print("  ", str(error).split("(Caused by")[-1].strip(" )")[:160])
    except requests.exceptions.ConnectionError as error:
        print("-> ConnectionError: el servidor cerró la conexión o no responde")
        print("  ", str(error)[:160])
    except requests.exceptions.Timeout:
        print("-> Timeout: el servidor no respondió a tiempo")


# Correcto: verify con la ruta del certificado. Ademas de cifrar, comprueba que
# el servidor presenta justo ese certificado (y que el nombre y la vigencia son validos).
intentar("1. verify=certificado.pem (correcto): crear incidencia",
         lambda: requests.post(f"{BASE}/incidencias",
                               json={"tipo": "alerta", "descripcion": "Registro enviado por HTTPS"},
                               verify=CERTIFICADO, timeout=10))
intentar("1. verify=certificado.pem (correcto): listar",
         lambda: requests.get(f"{BASE}/incidencias", verify=CERTIFICADO, timeout=10))

# Sin indicar el certificado, requests usa las CA publicas y no conoce la nuestra.
intentar("2. verificacion por defecto (sin indicar el certificado)",
         lambda: requests.get(f"{BASE}/incidencias", timeout=10))

# verify=False: cifra pero NO verifica con quien habla. Aparece InsecureRequestWarning.
intentar("3. verify=False (mala práctica, equivale a curl -k)",
         lambda: requests.get(f"{BASE}/incidencias", verify=False, timeout=10))

# HTTP plano contra un puerto TLS: el servidor espera un saludo TLS y no lo recibe.
intentar("4. http:// contra el puerto TLS",
         lambda: requests.get("http://localhost:8443/incidencias", timeout=10))
