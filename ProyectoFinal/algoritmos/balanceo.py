"""Reequilibra una asignación sin romper conflictos entre vecinos cercanos."""


def balancear_asignacion(asignacion_original, grafo_conflictos, domicilios_por_id, cantidad_zonas):
    """Mueve domicilios desde zonas más cargadas a zonas menos cargadas.

    Solo realiza el movimiento si la zona destino no contiene un domicilio
    conflictivo conectado en el grafo de proximidad.

    Entradas:
        asignacion_original: diccionario de domicilio -> color producido por greedy.
        grafo_conflictos: aristas que representan domicilios conflictivos.
        domicilios_por_id: diccionario auxiliar reservado para consultas futuras.
        cantidad_zonas: número de vehículos y, por tanto, número de colores válidos.

    Salida:
        Nueva asignación independiente de la original, conservando cada domicilio
        exactamente una vez y sin introducir conflictos nuevos.

    El recorrido ordenado permite resultados deterministas. Cada domicilio se
    considera una sola vez y solamente puede trasladarse a una zona con menos carga.
    """
    asignacion = dict(asignacion_original)
    # El orden lexicográfico hace que el balanceo sea reproducible entre ejecuciones.
    ids_ordenados = sorted(asignacion)

    for identificador in ids_ordenados:
        color_actual = asignacion[identificador]
        # Recuperar los colores vecinos permite comprobar la misma restricción del coloreado.
        colores_vecinos = {
            asignacion[vecino] for vecino in grafo_conflictos.neighbors(identificador)
        }
        # Las cargas se recalculan antes de decidir el movimiento de cada domicilio.
        cargas = {}
        for color in range(cantidad_zonas):
            cargas[color] = sum(1 for valor in asignacion.values() if valor == color)

        for color in range(cantidad_zonas):
            # Dos condiciones son obligatorias: no ser vecino conflictivo y tener menor carga.
            if color not in colores_vecinos and cargas[color] < cargas[color_actual]:
                asignacion[identificador] = color
                break
    return asignacion
