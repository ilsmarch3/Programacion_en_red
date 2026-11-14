#!/usr/bin/env bash
# Practica 9, ejercicio 6 - Consumir la bitacora HTTPS con curl de varias maneras.
# Requiere: bash generar_certificado.sh  y  python3 servidor_bitacora.py (otra terminal).
cd "$(dirname "$0")" || exit 1
mkdir -p evidencias
B="https://localhost:8443"

c() {   # c <titulo> <argumentos de curl...>
  titulo="$1"; shift
  mostrado="curl"
  for arg in "$@"; do
    case "$arg" in *[\ \"\{\&\?]*) mostrado="$mostrado '$arg'" ;; *) mostrado="$mostrado $arg" ;; esac
  done
  echo; echo "### $titulo"; echo "\$ $mostrado"
  curl -sS -i "$@"; codigo=$?; echo; echo "[curl terminó con código $codigo]"
}

{
c "1. Con --cacert (correcto: cifra y verifica)"        --cacert certificado.pem "$B/incidencias"
c "2. Con -k (funciona, pero apaga la verificación)"    -k "$B/incidencias"
c "3. HTTP plano contra el puerto TLS (falla)"          http://localhost:8443/incidencias
c "4. Sin --cacert ni -k (falla: certificado desconocido)" "$B/incidencias"
c "5. El CRUD no cambió: POST sobre HTTPS"              --cacert certificado.pem -X POST "$B/incidencias" -H 'Content-Type: application/json' -d '{"tipo": "vulnerabilidad", "descripcion": "SSH con contrasena debil"}'
c "6. El CRUD no cambió: PATCH sobre HTTPS"             --cacert certificado.pem -X PATCH "$B/incidencias/1" -H 'Content-Type: application/json' -d '{"estado": "resuelta"}'
echo; echo "### 7. Detalle de la negociación TLS"
echo "\$ curl -v --cacert certificado.pem $B/ 2>&1 | grep -E 'SSL connection|subject:|issuer:|expire date|SSL certificate verify'"
curl -sv --cacert certificado.pem "$B/" 2>&1 | grep -E "SSL connection|subject:|issuer:|expire date|SSL certificate verify"
} 2>&1 | tee evidencias/ej6_curl.txt
