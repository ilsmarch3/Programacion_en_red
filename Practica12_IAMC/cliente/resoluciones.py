"""Funcionalidad 3: resolver incidente."""
import api


def resolver():
    """Captura el id y la acción tomada, resuelve el incidente y confirma."""
    incidente_id = int(input("ID del incidente a resolver: ").strip())
    accion = input("Acción tomada: ").strip()

    respuesta = api.resolver_incidente(incidente_id, accion)

    # TODO 6: mostrar ID y estado del incidente resuelto
    print("\nIncidente resuelto correctamente.")
    print(f"  ID:     {respuesta['id']}")
    print(f"  Estado: {respuesta['estado']}")
