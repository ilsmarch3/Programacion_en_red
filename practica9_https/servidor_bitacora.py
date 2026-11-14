"""Practica 9 (ejercicio 6) - Bitacora de incidencias sobre HTTPS.

Es el servidor de la Practica 8 SIN cambios en el CRUD: solo se agrego `ssl` y
el arranque (al final del archivo) envuelve el socket con TLS. Escucha en
https://localhost:8443 y necesita certificado.pem y llave.pem (generar_certificado.sh).

(Descripcion original de la Practica 8)

Solo biblioteca estandar. Las incidencias viven en incidencias.json (memoria no
volatil); los logs y contadores son de la sesion y vuelven a cero al arrancar.

Rutas
  GET    /                        descripcion del servicio
  GET    /incidencias             lista; filtros ?tipo=...&estado=... (combinables)
  GET    /incidencias/<id>        una incidencia
  POST   /incidencias             crea (201)
  PUT    /incidencias/<id>        reemplaza completa (200)           [ejercicio 4]
  PATCH  /incidencias/<id>        modifica campos (200)
  DELETE /incidencias/<id>        elimina (204, sin cuerpo)
  GET    /logs, /contadores       auditoria de la sesion
"""
import http.server, json, time, ssl
from urllib.parse import urlparse, parse_qs

PUERTO = 8443                                     # puerto HTTPS de la practica 9
CERTIFICADO = "certificado.pem"
LLAVE = "llave.pem"
ARCHIVO = "incidencias.json"                      # la "base de datos": un archivo JSON
ESTADOS_VALIDOS = ("abierta", "en_proceso", "resuelta")   # ejercicio 1
siguiente_id = 1


def cargar():
    """Lee las incidencias del archivo JSON al arrancar el servidor."""
    global siguiente_id
    try:
        with open(ARCHIVO, encoding="utf-8") as f:
            datos = json.load(f)
        if datos:
            # El folio siguiente se recupera del archivo para no repetir ids
            # aunque el servidor se reinicie.
            siguiente_id = max(i["id"] for i in datos) + 1
        return datos
    except (FileNotFoundError, json.JSONDecodeError):
        return []          # primera ejecucion o archivo corrupto: empezar vacio


def guardar():
    """Reescribe el archivo JSON con la lista actual de incidencias."""
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(incidencias, f, ensure_ascii=False, indent=2)


incidencias = cargar()      # al arrancar, recupera lo que habia en disco
logs = []                   # bitacora de peticiones (solo de esta sesion)
contadores = {
    "peticiones_totales": 0,
    "por_metodo": {"GET": 0, "POST": 0, "PUT": 0, "PATCH": 0, "DELETE": 0, "HEAD": 0},
    "por_familia": {"2xx": 0, "4xx": 0, "5xx": 0},
    "incidencias_por_tipo": {"alerta": 0, "vulnerabilidad": 0, "incidente": 0},
}


def mensaje_estado_invalido():
    return {"error": "estado inválido; valores válidos: " + ", ".join(ESTADOS_VALIDOS)}


def proteger(metodo_http):
    """Decorador: si un do_* lanza una excepcion inesperada, responde 500 en JSON.

    Asi un error de programacion o de disco no tumba la conexion ni llega al
    cliente como un traceback; el detalle se imprime solo en la terminal del servidor.
    """
    def envoltura(self):
        try:
            metodo_http(self)
        except Exception as error:
            print(f"[500] excepción atrapada en {self.command} {self.path}: {error!r}")
            try:
                self._enviar(500, {"error": "error interno del servidor"})
            except OSError:
                pass       # el cliente ya se fue; nada mas que hacer
    return envoltura


class Manejador(http.server.BaseHTTPRequestHandler):
    # --- utilidades --------------------------------------------------------
    def _leer_json(self):
        """Lee el cuerpo de la peticion y lo interpreta como JSON."""
        try:
            tam = int(self.headers.get("Content-Length", 0))
            return json.loads(self.rfile.read(tam).decode("utf-8"))
        except (ValueError, json.JSONDecodeError):
            return None    # cuerpo ausente o JSON invalido (UnicodeDecodeError es ValueError)

    def _enviar(self, codigo, datos=None):
        """Envia la respuesta JSON y anota la peticion en logs y contadores."""
        cuerpo = b"" if datos is None else json.dumps(datos, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(cuerpo)
        logs.append({"hora": time.strftime("%H:%M:%S"),
                     "metodo": self.command, "ruta": self.path, "codigo": codigo})
        contadores["peticiones_totales"] += 1
        contadores["por_metodo"][self.command] = contadores["por_metodo"].get(self.command, 0) + 1
        familia = f"{codigo // 100}xx"
        contadores["por_familia"][familia] = contadores["por_familia"].get(familia, 0) + 1

    def _id_de_ruta(self, url):
        """Devuelve el id entero de /incidencias/<id>, o None tras responder 400."""
        try:
            return int(url.path.split("/")[2])
        except (ValueError, IndexError):
            self._enviar(400, {"error": "id debe ser entero"})
            return None

    def log_message(self, formato, *args):
        """Muestra cada peticion en la terminal del servidor (incluye las que
        genera la propia biblioteca, como el 501)."""
        print(f"[{time.strftime('%H:%M:%S')}] {self.address_string()} {formato % args}")

    # --- HEAD ----------------------------------------------------------------
    @proteger
    def do_HEAD(self):
        url = urlparse(self.path)
        if url.path in ("/", "/incidencias", "/logs", "/contadores"):
            self._enviar(200)
        else:
            self._enviar(404)

    # --- GET: consultar por ruta y por parametros ------------------------------
    @proteger
    def do_GET(self):
        url = urlparse(self.path)
        parametros = parse_qs(url.query)          # {"tipo": ["alerta"]}: valores en lista

        if url.path == "/":
            self._enviar(200, {
                "servicio": "Bitácora de incidencias",
                "rutas": ["GET /incidencias", "GET /incidencias/<id>",
                          "POST /incidencias", "PUT /incidencias/<id>",
                          "PATCH /incidencias/<id>", "DELETE /incidencias/<id>",
                          "GET /logs", "GET /contadores"],
            })

        elif url.path == "/incidencias":
            lista = incidencias
            # Filtros independientes y combinables (ejercicio 5): cada uno
            # recorta la lista que dejo el anterior.
            if "tipo" in parametros:
                lista = [i for i in lista if i["tipo"] == parametros["tipo"][0]]
            if "estado" in parametros:
                lista = [i for i in lista if i["estado"] == parametros["estado"][0]]
            self._enviar(200, lista)

        elif url.path.startswith("/incidencias/"):
            buscado = self._id_de_ruta(url)
            if buscado is None:
                return
            for inc in incidencias:
                if inc["id"] == buscado:
                    self._enviar(200, inc)
                    return
            self._enviar(404, {"error": f"incidencia {buscado} no encontrada"})

        elif url.path == "/logs":
            self._enviar(200, logs)

        elif url.path == "/contadores":
            self._enviar(200, contadores)

        else:
            self._enviar(404, {"error": f"ruta no conocida: {url.path}"})

    # --- POST: crear y guardar en disco ------------------------------------------
    @proteger
    def do_POST(self):
        global siguiente_id
        url = urlparse(self.path)
        if url.path != "/incidencias":
            self._enviar(404, {"error": f"ruta no conocida: {url.path}"})
            return

        datos = self._leer_json()
        if not isinstance(datos, dict):
            self._enviar(400, {"error": "el cuerpo debe ser JSON válido"})
            return
        faltan = [c for c in ("tipo", "descripcion") if c not in datos]
        if faltan:
            self._enviar(400, {"error": f"faltan campos: {', '.join(faltan)}"})
            return
        estado = str(datos.get("estado", "abierta"))        # opcional; por defecto abierta
        if estado not in ESTADOS_VALIDOS:                   # ejercicio 1
            self._enviar(400, mensaje_estado_invalido())
            return

        incidencia = {
            "id": siguiente_id,
            "tipo": str(datos["tipo"]),
            "descripcion": str(datos["descripcion"]),
            "estado": estado,
            "hora": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        siguiente_id += 1
        incidencias.append(incidencia)
        contadores["incidencias_por_tipo"][incidencia["tipo"]] = (
            contadores["incidencias_por_tipo"].get(incidencia["tipo"], 0) + 1)
        guardar()                                            # aqui se escribe incidencias.json
        self._enviar(201, incidencia)

    # [INICIO PUT]  --- ejercicio 4: reemplazo completo ---------------------------
    @proteger
    def do_PUT(self):
        url = urlparse(self.path)
        if not url.path.startswith("/incidencias/"):
            self._enviar(404, {"error": f"ruta no conocida: {url.path}"})
            return
        buscado = self._id_de_ruta(url)
        if buscado is None:
            return

        datos = self._leer_json()
        if not isinstance(datos, dict):
            self._enviar(400, {"error": "el cuerpo debe ser JSON válido"})
            return
        faltan = [c for c in ("tipo", "descripcion") if c not in datos]
        if faltan:                                  # PUT reemplaza todo: tipo y descripcion son obligatorios
            self._enviar(400, {"error": f"faltan campos: {', '.join(faltan)}"})
            return

        for posicion, inc in enumerate(incidencias):
            if inc["id"] == buscado:
                # Se construye un registro NUEVO: conserva el id original, el
                # estado vuelve a "abierta" (aunque el cuerpo traiga otro) y la
                # hora se renueva porque es un registro nuevo.
                incidencias[posicion] = {
                    "id": inc["id"],
                    "tipo": str(datos["tipo"]),
                    "descripcion": str(datos["descripcion"]),
                    "estado": "abierta",
                    "hora": time.strftime("%Y-%m-%d %H:%M:%S"),
                }
                guardar()
                self._enviar(200, incidencias[posicion])
                return
        self._enviar(404, {"error": f"incidencia {buscado} no encontrada"})
    # [FIN PUT]

    # --- PATCH: modificar campos --------------------------------------------------
    @proteger
    def do_PATCH(self):
        url = urlparse(self.path)
        if not url.path.startswith("/incidencias/"):
            self._enviar(404, {"error": f"ruta no conocida: {url.path}"})
            return
        buscado = self._id_de_ruta(url)
        if buscado is None:
            return

        datos = self._leer_json()
        if not isinstance(datos, dict):
            self._enviar(400, {"error": "el cuerpo debe ser JSON válido"})
            return
        # Se valida TODO antes de modificar nada: un PATCH con un estado malo no
        # debe dejar la incidencia a medio cambiar.
        if "estado" in datos and str(datos["estado"]) not in ESTADOS_VALIDOS:   # ejercicio 1
            self._enviar(400, mensaje_estado_invalido())
            return

        for inc in incidencias:
            if inc["id"] == buscado:
                for campo in ("tipo", "descripcion", "estado"):   # el id jamas cambia
                    if campo in datos:
                        inc[campo] = str(datos[campo])
                guardar()                                         # el cambio queda en el archivo
                self._enviar(200, inc)
                return
        self._enviar(404, {"error": f"incidencia {buscado} no encontrada"})

    # --- DELETE: eliminar sin cuerpo de respuesta ----------------------------------
    @proteger
    def do_DELETE(self):
        url = urlparse(self.path)
        if not url.path.startswith("/incidencias/"):
            self._enviar(404, {"error": f"ruta no conocida: {url.path}"})
            return
        buscado = self._id_de_ruta(url)
        if buscado is None:
            return

        for posicion, inc in enumerate(incidencias):
            if inc["id"] == buscado:
                del incidencias[posicion]
                guardar()                    # el archivo tambien lo olvida
                self._enviar(204)            # 204 No Content: sin cuerpo
                return
        self._enviar(404, {"error": f"incidencia {buscado} no encontrada"})


if __name__ == "__main__":
    contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    try:
        contexto.load_cert_chain(CERTIFICADO, LLAVE)
    except (FileNotFoundError, ssl.SSLError) as error:
        print(f"No se pudo cargar {CERTIFICADO} / {LLAVE} ({error}).")
        print("Genera los archivos con: bash generar_certificado.sh")
        raise SystemExit(1)

    servidor = http.server.HTTPServer(("localhost", PUERTO), Manejador)
    # TLS va por debajo de HTTP: se envuelve el socket y el CRUD no se entera.
    servidor.socket = contexto.wrap_socket(servidor.socket, server_side=True)
    print(f"Bitácora HTTPS en https://localhost:{PUERTO}  (archivo de datos: {ARCHIVO})")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido por el usuario")
    finally:
        servidor.server_close()
