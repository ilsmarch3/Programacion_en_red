#!/usr/bin/env bash
# Practica 8, ejercicio 2 - Demuestra que las incidencias sobreviven al reinicio
# y que /logs y /contadores vuelven a cero. Arranca y detiene el servidor solo.
# Uso: bash demo_persistencia.sh   (borra incidencias.json para empezar limpio)
cd "$(dirname "$0")" || exit 1
B="http://localhost:8001"; J='Content-Type: application/json'
SALIDA="evidencias/ejercicio2_persistencia.txt"; mkdir -p evidencias
rm -f incidencias.json

arrancar() { python3 servidor_bitacora.py >/dev/null 2>&1 & PID=$!; sleep 1; }
detener()  { kill $PID 2>/dev/null; wait $PID 2>/dev/null; }

{
echo "### 1. Servidor limpio: creo dos incidencias"
arrancar
curl -s -X POST $B/incidencias -H "$J" -d '{"tipo": "alerta", "descripcion": "Primera"}'; echo
curl -s -X POST $B/incidencias -H "$J" -d '{"tipo": "vulnerabilidad", "descripcion": "Segunda"}'; echo
echo; echo "### 2. Contenido de incidencias.json"; cat incidencias.json
echo; echo "### 3. Contadores antes de detener"; curl -s $B/contadores; echo
detener
echo; echo "### 4. Servidor detenido (Ctrl+C) y vuelto a arrancar"
arrancar
echo "GET /incidencias (siguen ahí):"; curl -s $B/incidencias; echo
echo; echo "POST nueva (el id debe continuar en 3):"
curl -s -X POST $B/incidencias -H "$J" -d '{"tipo": "incidente", "descripcion": "Tercera"}'; echo
echo; echo "### 5. Contadores y logs tras el reinicio (empezaron en cero)"
curl -s $B/contadores; echo
curl -s $B/logs; echo
detener
} 2>&1 | tee "$SALIDA"
rm -f incidencias.json
