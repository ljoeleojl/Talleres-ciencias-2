"""Implementación explícita de Dijkstra sobre pesos de longitud vial."""

import heapq


def dijkstra(grafo, origen, destino=None):
    """Calcula distancias desde origen usando el algoritmo Dijkstra explícito.

    Cuando destino se indica reconstruye un camino físico. Si destino es None,
    devuelve todas las distancias y predecesores alcanzables desde el origen.

    Entradas:
        grafo: red vial NetworkX cuyos arcos contienen ``length`` en metros.
        origen: nodo desde el que comienza la exploración.
        destino: nodo opcional que permite detener el algoritmo antes de explorar
            todo el grafo.

    Salidas:
        Con destino: tupla ``(distancia_metros, camino_nodos)``.
        Sin destino: tupla ``(distancias, anteriores)`` para alcanzar cualquier nodo.

    Complejidad aproximada: O((V + E) log V), por la cola de prioridad.
    El grafo debe tener pesos no negativos, condición que cumplen las longitudes viales.
    """
    # Las distancias conocidas empiezan sin costos acumulados en el punto de partida.
    distancias = {origen: 0.0}
    # ``anteriores`` permite reconstruir el recorrido cuando se alcanza el destino.
    anteriores = {}
    # La tupla (distancia, nodo) hace que la cola extraiga primero el candidato más cercano.
    cola = [(0.0, origen)]

    while cola:
        # El valor extraído ya es candidato mínimo entre los que están pendientes.
        distancia_actual, nodo_actual = heapq.heappop(cola)
        # Una entrada vieja de la cola puede quedar obsoleta después de encontrar un camino mejor.
        if distancia_actual > distancias.get(nodo_actual, float("inf")):
            continue
        # Cuando se busca un destino único, detenerse al sacarlo garantiza el camino mínimo.
        if destino is not None and nodo_actual == destino:
            break

        for vecino, datos_aristas in grafo[nodo_actual].items():
            # En multígrafos puede haber varias vías paralelas: se conserva la de menor peso.
            if grafo.is_multigraph():
                peso = min(
                    float(datos.get("length", datos.get("weight", 1.0)))
                    for datos in datos_aristas.values()
                )
            else:
                # En grafos simples la longitud viene directamente en el atributo de la arista.
                peso = float(
                    datos_aristas.get("length", datos_aristas.get("weight", 1.0))
                )
            nueva_distancia = distancia_actual + peso
            # Solo se mejora el registro si la alternativa encontrada es estrictamente menor.
            if nueva_distancia < distancias.get(vecino, float("inf")):
                distancias[vecino] = nueva_distancia
                anteriores[vecino] = nodo_actual
                heapq.heappush(cola, (nueva_distancia, vecino))

    if destino is None:
        return distancias, anteriores
    # Esta comprobación evita reconstruir rutas hacia componentes o nodos desconectados.
    if destino not in distancias:
        return None, []

    # Se parte del destino y se siguen los predecesores hasta llegar al origen.
    camino = [destino]
    while camino[-1] != origen:
        anterior = anteriores.get(camino[-1])
        if anterior is None:
            return None, []
        camino.append(anterior)
    camino.reverse()
    return distancias[destino], camino
