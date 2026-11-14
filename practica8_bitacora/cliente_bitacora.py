"""Practica 8 - Cliente en Python (requests) para la bitacora de incidencias.

Recorre el ciclo completo del CRUD y los casos de error. Requiere el servidor
corriendo en http://localhost:8001 y la biblioteca requests (pip install requests).
"""
import requests

BASE = "http://localhost:8001"
TIEMPO = 10


def titulo(texto):
    print(f"\n=== {texto} ===")


def mostrar(r):
    """Imprime codigo y cuerpo; el 204 no trae cuerpo."""
    cuerpo = r.json() if r.content else "(sin cuerpo)"
    print(f"{r.request.method} {r.request.path_url} -> {r.status_code}  {cuerpo}")


def main():
    # --- Create: los datos van en el cuerpo (json=) -----------------------------------
    titulo("Crear (POST)")
    r = requests.post(f"{BASE}/incidencias",
                      json={"tipo": "alerta", "descripcion": "Escaneo de puertos"}, timeout=TIEMPO)
    mostrar(r)
    creada = r.json()
    segunda = requests.post(f"{BASE}/incidencias",
                            json={"tipo": "vulnerabilidad", "descripcion": "SSH con contrasena debil"},
                            timeout=TIEMPO).json()
    tercera = requests.post(f"{BASE}/incidencias",
                            json={"tipo": "alerta", "descripcion": "Intento de acceso no autorizado"},
                            timeout=TIEMPO).json()
    print("ids creados:", creada["id"], segunda["id"], tercera["id"])

    # --- Read: el filtro va en la URL (params=) -------------------------------------------
    titulo("Consultar (GET)")
    mostrar(requests.get(f"{BASE}/incidencias", timeout=TIEMPO))
    mostrar(requests.get(f"{BASE}/incidencias/{creada['id']}", timeout=TIEMPO))
    mostrar(requests.get(f"{BASE}/incidencias", params={"tipo": "alerta"}, timeout=TIEMPO))

    # --- Update: id en la ruta, cambios en el cuerpo ----------------------------------------
    titulo("Modificar (PATCH) y filtros combinados")
    mostrar(requests.patch(f"{BASE}/incidencias/{creada['id']}",
                           json={"estado": "resuelta"}, timeout=TIEMPO))
    mostrar(requests.patch(f"{BASE}/incidencias/{tercera['id']}",
                           json={"estado": "en_proceso"}, timeout=TIEMPO))
    for filtros in ({"tipo": "alerta", "estado": "abierta"},
                    {"tipo": "alerta", "estado": "resuelta"},
                    {"tipo": "alerta", "estado": "en_proceso"},
                    {"estado": "abierta"},
                    {"tipo": "incidente"}):
        r = requests.get(f"{BASE}/incidencias", params=filtros, timeout=TIEMPO)
        print(f"filtros {filtros} -> {r.status_code}, {len(r.json())} resultado(s):",
              [i["id"] for i in r.json()])

    titulo("Reemplazar (PUT)")
    mostrar(requests.put(f"{BASE}/incidencias/{segunda['id']}",
                         json={"tipo": "incidente", "descripcion": "Servidor SSH comprometido"},
                         timeout=TIEMPO))

    # --- Errores: comprobar el codigo antes de usar el cuerpo ------------------------------------
    titulo("Errores esperados (4xx)")
    r = requests.get(f"{BASE}/incidencias/999", timeout=TIEMPO)
    if r.status_code == 404:
        print("no existe:", r.json()["error"])
    mostrar(requests.post(f"{BASE}/incidencias", data="esto no es json", timeout=TIEMPO))
    mostrar(requests.post(f"{BASE}/incidencias", json={"tipo": "alerta"}, timeout=TIEMPO))
    mostrar(requests.post(f"{BASE}/incidencias",
                          json={"tipo": "alerta", "descripcion": "x", "estado": "cerrada"}, timeout=TIEMPO))
    mostrar(requests.patch(f"{BASE}/incidencias/{creada['id']}",
                           json={"estado": "cerrada"}, timeout=TIEMPO))
    mostrar(requests.put(f"{BASE}/incidencias/{creada['id']}", json={"tipo": "alerta"}, timeout=TIEMPO))
    mostrar(requests.get(f"{BASE}/incidencias/abc", timeout=TIEMPO))

    # --- Delete -------------------------------------------------------------------------------------
    titulo("Eliminar (DELETE)")
    mostrar(requests.delete(f"{BASE}/incidencias/{tercera['id']}", timeout=TIEMPO))
    mostrar(requests.delete(f"{BASE}/incidencias/{tercera['id']}", timeout=TIEMPO))

    # --- La auditoria del servidor, desde fuera -----------------------------------------------------
    titulo("Auditoría del servidor")
    print("contadores:", requests.get(f"{BASE}/contadores", timeout=TIEMPO).json())
    logs = requests.get(f"{BASE}/logs", timeout=TIEMPO).json()
    print(f"logs: {len(logs)} registros; los últimos 3:")
    for registro in logs[-3:]:
        print("  ", registro)


try:
    main()
except requests.exceptions.ConnectionError:
    print("No se pudo conectar: ¿está corriendo servidor_bitacora.py en el puerto 8001?")
except requests.exceptions.Timeout:
    print("El servidor no respondió a tiempo")
