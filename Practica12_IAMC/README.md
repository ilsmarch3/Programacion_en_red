# Práctica 12 · Cliente que consume una API web
Programación en Red · NRC 19141

Cliente de consola en Python (`requests`) para la API REST de bitácora de incidentes.
El servicio (`servicio/servicio_minimo.py`) es infraestructura proporcionada y **no se modifica**.

## Instalación y ejecución
```bash
git clone <URL_DEL_REPOSITORIO> && cd <carpeta>
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python servicio/servicio_minimo.py     # terminal 1
python cliente/main.py                 # terminal 2
```

## Estructura
- `cliente/api.py`: toda la comunicación HTTP (TODO 1-3), con `BASE_URL` configurable y `timeout=5`.
- `cliente/activos.py`: listar activos (TODO 4).
- `cliente/incidentes.py`: registrar incidente (TODO 5).
- `cliente/resoluciones.py`: resolver incidente (TODO 6).
- `cliente/main.py`: menú y manejo de errores (proporcionado).

## Pruebas (completar con tus capturas)
| Caso | Entrada | Resultado | Código |
|---|---|---|---|
| Listar activos | Menú → 1 | Tabla con PC-LAB-01 | 200 |
| Registrar incidente válido | Menú → 2 (1, "Puerto 23 abierto", alta) | ID 1, estado abierto | 201 |
| Activo inexistente | activo_id = 999 | "Error del servicio: 404" | 404 |
| Resolver incidente abierto | Menú → 3 (id 1) | Estado resuelto | 200 |
| Resolver ya resuelto | Menú → 3 (id 1) | "Error del servicio: 409" | 409 |
| Servicio apagado | Cualquier opción | "No se pudo contactar al servicio" | excepción |

## Comprobaciones de comprensión (temas 2 a 5)

**2. Clientes, servicios e intermediarios.** El cliente no necesita saber si habla con el servicio final o con un proxy porque todos usan la misma interfaz HTTP (métodos, códigos de estado, representaciones); el intermediario es transparente. La caché de un intermediario responde consultas repetidas sin llegar al servicio, reduciendo carga y latencia.

**3. Serialización.** El diccionario de Python es una estructura en memoria; el texto JSON es una cadena de caracteres transmisible (usa comillas dobles, `true/false/null`). Si el JSON está mal formado, `json.loads()` lanza `json.JSONDecodeError` (subclase de `ValueError`).

**4. APIs orientadas a recursos.** Para registrar un incidente se usa POST; para marcarlo como resuelto, PUT (actualiza un recurso existente). 400 significa que la solicitud está mal formada (JSON inválido o campo faltante); 404 que el recurso no existe. Resolver dos veces un incidente es 409 porque la solicitud es válida pero entra en conflicto con el estado actual del recurso (ya está cerrado).

**5. Tecnologías e integración.** `requests` ofrece una API sencilla (`json=`, `.json()`, `timeout`, `raise_for_status`), mientras que `urllib` viene en la biblioteca estándar pero es más verbosa y manual. El contrato (URLs, métodos, códigos y formato JSON) es el único acuerdo necesario porque ninguna parte requiere conocer la implementación interna de la otra (Flask/SQLite vs. Python/requests).

## Commits sugeridos
1. `Estructura base de la práctica 12` 2. `Implementa api.py (TODO 1-3)` 3. `Implementa activos, incidentes y resoluciones (TODO 4-6)` 4. `Pruebas y capturas` 5. `README final`
