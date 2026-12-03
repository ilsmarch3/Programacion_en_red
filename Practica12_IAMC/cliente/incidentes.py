"""Funcionalidad 2: registrar incidente."""
import api

SEVERIDADES = ("baja", "media", "alta", "critica")


def registrar():
    """Captura los datos, registra el incidente y confirma al usuario."""
    activo_id = int(input("ID del activo afectado: ").strip())
    descripcion = input("Descripción del incidente: ").strip()
    severidad = input(f"Severidad ({'/'.join(SEVERIDADES)}): ").strip().lower()

    respuesta = api.registrar_incidente(activo_id, descripcion, severidad)

    # TODO 5: mostrar ID y estado del incidente registrado
    print("\nIncidente registrado correctamente.")
    print(f"  ID asignado: {respuesta['id']}")
    print(f"  Estado:      {respuesta['estado']}")
