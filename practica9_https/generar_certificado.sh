#!/usr/bin/env bash
# Practica 9, ejercicios 1 y 2: genera llave + certificado autofirmado y lo inspecciona.
# Uso: bash generar_certificado.sh
cd "$(dirname "$0")" || exit 1
mkdir -p evidencias

if [ -e llave.pem ] || [ -e certificado.pem ]; then
  echo "Ya existen llave.pem o certificado.pem; bórralos primero si quieres regenerarlos."
  exit 1
fi

echo "### Ejercicio 1: generar llave privada y certificado autofirmado"
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout llave.pem -out certificado.pem -days 365 \
  -subj "/CN=localhost" \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" 2>/dev/null || { echo "openssl falló"; exit 1; }
chmod 600 llave.pem          # solo tu usuario puede leer la llave privada
ls -l llave.pem certificado.pem

echo; echo "### Ejercicio 2: inspeccionar el certificado"
openssl x509 -in certificado.pem -text -noout > evidencias/ej2_certificado_completo.txt
{
  grep -E "Issuer:|Subject:|Not Before|Not After|Signature Algorithm" evidencias/ej2_certificado_completo.txt | head -5
  grep -E "Public-Key" evidencias/ej2_certificado_completo.txt
  grep -A1 "Subject Alternative Name" evidencias/ej2_certificado_completo.txt
} | sed 's/^ *//' | tee evidencias/ej2_resumen.txt
echo; echo "Salida completa en evidencias/ej2_certificado_completo.txt"
echo "RECUERDA: llave.pem está en .gitignore y no debe subirse a Git."
