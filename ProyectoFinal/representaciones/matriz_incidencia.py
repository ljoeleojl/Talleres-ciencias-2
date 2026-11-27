"""Matriz nodo-arista construida directamente desde el grafo."""

import pandas as pd
from representaciones.identificadores import IdentificadoresRepresentacion


class MatrizIncidencia:
    def __init__(self, grafo, domicilios=None):
        self.grafo = grafo
        self.nodos = list(grafo.nodes())
        self.identificadores = IdentificadoresRepresentacion(grafo, domicilios)
        self.indice_nodos = {nodo: i for i, nodo in enumerate(self.nodos)}
        self.aristas = list(grafo.edges(keys=True, data=True)) if grafo.is_multigraph() else list(grafo.edges(data=True))
        self.ids_aristas = {id(datos): i for i, (_, _, _, datos) in enumerate(self.aristas)} if grafo.is_multigraph() else {}
        self.datos = [[0 for _ in self.aristas] for _ in self.nodos]

        for indice_arista, arista in enumerate(self.aristas):
            if grafo.is_multigraph():
                origen, destino, clave, datos = arista
            else:
                origen, destino, datos = arista
            if grafo.is_directed():
                self.datos[self.indice_nodos[origen]][indice_arista] = -1
                self.datos[self.indice_nodos[destino]][indice_arista] = 1
            else:
                self.datos[self.indice_nodos[origen]][indice_arista] = 1
                self.datos[self.indice_nodos[destino]][indice_arista] = 1

    def consultar(self, inicio=0, fin=None):
        if fin is None:
            fin = len(self.aristas)
        inicio = max(0, min(int(inicio), len(self.aristas)))
        fin = max(inicio, min(int(fin), len(self.aristas)))
        columnas = []
        for indice, arista in enumerate(self.aristas[inicio:fin], start=inicio + 1):
            nombre = f"A{indice:03d}"
            if self.grafo.graph.get("tipo") == "rutas_entre_domicilios":
                if self.grafo.is_multigraph():
                    origen, destino, _, datos = arista
                else:
                    origen, destino, datos = arista
                columnas.append(
                    f"{nombre} {datos['vehiculo']}:"
                    f"{self.identificadores.nombre_nodo(origen)}>"
                    f"{self.identificadores.nombre_nodo(destino)}"
                )
            else:
                columnas.append(nombre)
        filas = [fila[inicio:fin] for fila in self.datos]
        nombres_nodos = [self.identificadores.nombre_nodo(nodo) for nodo in self.nodos]
        return pd.DataFrame(filas, index=nombres_nodos, columns=columnas)
