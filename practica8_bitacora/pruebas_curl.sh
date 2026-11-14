#!/usr/bin/env bash
# Practica 8 - Pruebas con curl de todo el CRUD, los errores y los filtros.
# Requiere el servidor corriendo en localhost:8001 (python3 servidor_bitacora.py).
# Uso: bash pruebas_curl.sh        (guarda ademas la salida en evidencias/pruebas_curl.txt)
B="http://localhost:8001"
J='Content-Type: application/json'
mkdir -p "$(dirname "$0")/evidencias"
SALIDA="$(dirname "$0")/evidencias/pruebas_curl.txt"

c() {   # c <titulo> <argumentos de curl...>  : muestra el comando y su respuesta
  titulo="$1"; shift
  mostrado="curl"
  for arg in "$@"; do        # entrecomilla los argumentos con espacios o simbolos
    case "$arg" in *[\ \"\{\&\?]*) mostrado="$mostrado '$arg'" ;; *) mostrado="$mostrado $arg" ;; esac
  done
  echo; echo "### $titulo"; echo "\$ $mostrado"; curl -si "$@"; echo
}

{
c "Raíz"                              "$B/"
c "POST alerta (201)"                 -X POST "$B/incidencias" -H "$J" -d '{"tipo": "alerta", "descripcion": "Intento de acceso no autorizado"}'
c "POST vulnerabilidad (201)"         -X POST "$B/incidencias" -H "$J" -d '{"tipo": "vulnerabilidad", "descripcion": "SSH con contrasena debil"}'
c "POST incidente (201)"              -X POST "$B/incidencias" -H "$J" -d '{"tipo": "incidente", "descripcion": "Equipo con malware"}'
c "GET todas"                         "$B/incidencias"
c "GET una (id 1)"                    "$B/incidencias/1"
c "GET inexistente (404)"             "$B/incidencias/99"
c "GET id no entero (400)"            "$B/incidencias/abc"
c "POST no es JSON (400)"             -X POST "$B/incidencias" -d "esto no es json"
c "POST faltan campos (400)"          -X POST "$B/incidencias" -H "$J" -d '{"tipo": "alerta"}'
c "Ej.1 POST estado inválido (400)"   -X POST "$B/incidencias" -H "$J" -d '{"tipo": "alerta", "descripcion": "x", "estado": "cerrada"}'
c "PATCH estado resuelta (200)"       -X PATCH "$B/incidencias/1" -H "$J" -d '{"estado": "resuelta"}'
c "PATCH estado en_proceso (200)"     -X PATCH "$B/incidencias/3" -H "$J" -d '{"estado": "en_proceso"}'
c "Ej.1 PATCH estado inválido (400)"  -X PATCH "$B/incidencias/1" -H "$J" -d '{"estado": "cerrada"}'
c "PATCH inexistente (404)"           -X PATCH "$B/incidencias/99" -H "$J" -d '{"estado": "resuelta"}'
c "Ej.4 PUT reemplazo (200)"          -X PUT "$B/incidencias/2" -H "$J" -d '{"tipo": "incidente", "descripcion": "Servidor SSH comprometido"}'
c "Ej.4 PUT faltan campos (400)"      -X PUT "$B/incidencias/2" -H "$J" -d '{"tipo": "alerta"}'
c "Ej.4 PUT inexistente (404)"        -X PUT "$B/incidencias/99" -H "$J" -d '{"tipo": "alerta", "descripcion": "x"}'
c "Ej.5 filtro tipo"                  "$B/incidencias?tipo=incidente"
c "Ej.5 filtro estado"                "$B/incidencias?estado=resuelta"
c "Ej.5 tipo + estado (hay resultado)" "$B/incidencias?tipo=incidente&estado=en_proceso"
c "Ej.5 tipo + estado (sin resultado)" "$B/incidencias?tipo=alerta&estado=abierta"
c "HEAD /incidencias"                 -I "$B/incidencias"
c "DELETE (204, sin cuerpo)"          -X DELETE "$B/incidencias/1"
c "DELETE otra vez (404)"             -X DELETE "$B/incidencias/1"
c "Contadores"                        "$B/contadores"
c "Logs"                              "$B/logs"
} 2>&1 | tee "$SALIDA"
