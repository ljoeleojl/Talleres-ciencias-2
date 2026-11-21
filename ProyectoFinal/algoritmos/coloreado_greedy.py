"""Construcción del grafo de conflictos y coloreado greedy con balanceo."""

import networkx as nx
import math


def haversine_metros(lat_a, lon_a, lat_b, lon_b):
    """Convierte dos coordenadas geográficas en distancia de superficie.

    Se utiliza la fórmula de Haversine porque los domicilios están expresados
    en latitud y longitud. El resultado se expresa en metros y evita confundir
    diferencias angulares con distancias reales.
    """
    radio = 6371000.0
    phi_a, phi_b = math.radians(lat_a), math.radians(lat_b)
    delta_phi = math.radians(lat_b - lat_a)
    delta_lambda = math.radians(lon_b - lon_a)
    a = math.sin(delta_phi / 2) ** 2 + math.cos(phi_a) * math.cos(phi_b) * math.sin(delta_lambda / 2) ** 2
    return 2 * radio * math.asin(min(1.0, math.sqrt(a)))


def construir_grafo_conflictos(domicilios, distancia_metros):
    """Construye el grafo auxiliar usado para aplicar la restricción de proximidad.

    Cada domicilio es un vértice identificado por ``D01``, ``D02``, etc.
    Se añade una arista solo si la distancia geográfica Haversine entre ambos
    domicilios no supera el radio configurado. El grafo resultante representa
    incompatibilidades, no calles: dos vértices conectados deben tener colores distintos.

    Complejidad aproximada: O(D²), adecuada para el conjunto pequeño de 30 a 50 entregas.
    """
    grafo = nx.Graph()
    # En un grafo no dirigido cada domicilio debe existir, incluso sin vecinos cercanos.
    for domicilio in domicilios:
        grafo.add_node(domicilio.identificador)

    # Comparar solo pares posteriores evita repetir i-j y j-i.
    for i, domicilio_a in enumerate(domicilios):
        for domicilio_b in domicilios[i + 1:]:
            distancia = haversine_metros(
                domicilio_a.latitud, domicilio_a.longitud,
                domicilio_b.latitud, domicilio_b.longitud,
            )
            # La distancia máxima configurable determina cuándo dos domicilios hacen conflicto.
            if distancia <= distancia_metros:
                grafo.add_edge(domicilio_a.identificador, domicilio_b.identificador)
    return grafo


def coloreado_greedy(grafo_conflictos, cantidad_zonas=None):
    """Asigna un color a cada domicilio respetando los vecinos conflictivos.

    Sin una cantidad fija de zonas, el algoritmo usa el menor número entero que
    no haya sido utilizado por los vecinos ya procesados. Con cantidad fija, que
    es el modo usado por la flota, selecciona entre los colores disponibles el
    que tenga menos domicilios asignados.

    Esta primera asignación procura equilibrio, pero no garantiza cargas iguales;
    por eso el módulo de balanceo realiza una segunda fase complementaria.

    Invariante principal: ningún par unido por una arista recibe el mismo color.
    Complejidad aproximada: O(V + E), más el costo de contar cargas disponibles.
    """
    asignacion = {}
    for nodo in grafo_conflictos.nodes():
        # Solo importan colores de vecinos ya procesados, pues los futuros no tienen asignación.
        colores_vecinos = {
            asignacion[vecino] for vecino in grafo_conflictos.neighbors(nodo)
            if vecino in asignacion
        }
        if cantidad_zonas is None:
            # Modo general: crea tantos colores como requiera la vecindad conflictiva.
            color = 0
            while color in colores_vecinos:
                color += 1
        else:
            # Modo flota: solamente se permiten los colores definidos por la cantidad de vehículos.
            disponibles = [color for color in range(cantidad_zonas) if color not in colores_vecinos]
            if disponibles:
                # Entre colores válidos se prioriza la zona con menor carga actual.
                cargas = {
                    color: sum(1 for valor in asignacion.values() if valor == color)
                    for color in disponibles
                }
                color = min(disponibles, key=lambda valor: cargas[valor])
            else:
                cargas = {
                    color: sum(1 for valor in asignacion.values() if valor == color)
                    for color in range(cantidad_zonas)
                }
                color = min(range(cantidad_zonas), key=lambda valor: cargas[valor])
        asignacion[nodo] = color
    return asignacion
