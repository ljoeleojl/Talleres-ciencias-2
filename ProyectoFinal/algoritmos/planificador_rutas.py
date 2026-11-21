"""Heurística de vecino más cercano y unión de caminos mínimos."""

from algoritmos.dijkstra import dijkstra


def vecino_mas_cercano(nodo_inicio, domicilios, grafo):
    """Ordena domicilios con la heurística del vecino más cercano.

    En cada paso elige el domicilio cuyo camino mínimo desde la ubicación
    actual tenga menor longitud. Devuelve el orden y los caminos utilizados.

    Estrategia:
        1. Mantener una lista de domicilios aún no visitados.
        2. Desde la ubicación actual, ejecutar Dijkstra hacia cada candidato.
        3. Seleccionar el candidato con menor distancia mínima.
        4. Agregarlo al orden y convertirlo en la nueva ubicación actual.

    Esta heurística no garantiza el recorrido global óptimo del problema TSP,
    pero ofrece una solución rápida y utiliza distancias reales de calles
    en lugar de aproximaciones rectilíneas.
    """
    sin_visitar = list(domicilios)
    actual = nodo_inicio
    orden = []
    caminos = {}

    while sin_visitar:
        # Las mejores variables se reinician en cada iteración de selección.
        mejor = None
        mejor_distancia = float("inf")
        mejor_camino = None
        for domicilio in sin_visitar:
            # Dijkstra entrega distancia y nodos físicos para este candidato.
            distancia, camino = dijkstra(grafo, actual, domicilio.nodo)
            if distancia is not None and distancia < mejor_distancia:
                mejor = domicilio
                mejor_distancia = distancia
                mejor_camino = camino
        if mejor is None:
            raise RuntimeError("Un domicilio asignado no tiene camino desde la ruta actual.")
        # Registrar primero el domicilio, luego eliminarlo de la lista pendiente.
        orden.append(mejor)
        caminos[(actual, mejor.nodo)] = mejor_camino
        sin_visitar.remove(mejor)
        actual = mejor.nodo

    return orden, caminos


def construir_ruta(nodo_deposito, domicilios, grafo):
    """Construye el recorrido físico completo de un único vehículo.

    Primero determina una secuencia de visitas mediante vecino más cercano.
    Luego obtiene con Dijkstra el camino real de calles entre cada par consecutivo.
    Finalmente, agrega el camino de regreso al depósito.

    La ruta devuelta contiene una secuencia de nodos consecutivos del grafo real,
    mientras que ``distancia_total`` suma las longitudes de todos sus segmentos.
    """
    if not domicilios:
        # Una zona vacía no genera viajes; el vehículo permanece en el depósito.
        return [nodo_deposito], 0.0

    # El orden representa qué domicilio se visita primero, segundo, etc.
    orden, caminos = vecino_mas_cercano(nodo_deposito, domicilios, grafo)
    # El recorrido físico siempre comienza con el nodo vial asociado al depósito.
    ruta = [nodo_deposito]
    distancia_total = 0.0
    actual = nodo_deposito

    for domicilio in orden:
        # Dijkstra repetido convierte el siguiente destino en calles existentes.
        distancia, camino = dijkstra(grafo, actual, domicilio.nodo)
        if camino is None:
            raise RuntimeError("No existe continuidad vial entre puntos de reparto.")
        # camino[1:] evita repetir el nodo actual al unir segmentos consecutivos.
        ruta.extend(camino[1:])
        distancia_total += distancia
        actual = domicilio.nodo

    # El regreso al depósito es una condición obligatoria de la ruta de reparto.
    distancia, camino = dijkstra(grafo, actual, nodo_deposito)
    if camino is None:
        raise RuntimeError("La ruta no puede regresar al depósito.")
    ruta.extend(camino[1:])
    distancia_total += distancia
    return ruta, distancia_total
