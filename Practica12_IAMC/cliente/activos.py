"""Funcionalidad 1: listar activos."""
import api


def listar():
    """Consulta los activos al servicio y los muestra en una tabla."""
    activos = api.listar_activos()
    print("\n--- Activos registrados ---")
    if not activos:
        print("No hay activos registrados.")
        return
    print(f"{'ID':<5}{'Nombre'}")
    print("-" * 30)
    # TODO 4: recorrer y presentar la lista de activos
    for activo in activos:
        print(f"{activo['id']:<5}{activo['nombre']}")
    print(f"\nTotal: {len(activos)} activo(s).")
