"""Matriz cuadrada de pesos reales entre los vértices del grafo."""

import pandas as pd
from representaciones.identificadores import IdentificadoresRepresentacion


class MatrizAdyacencia:
    def __init__(self, grafo, domicilios=None):
        self.grafo = grafo
        self.nodos = list(grafo.nodes())
        self.indice = {nodo: i for i, nodo in enumerate(self.nodos)}
        self.identificadores = IdentificadoresRepresentacion(grafo, domicilios)
        self.datos = [[0.0 for _ in self.nodos] for _ in self.nodos]

        for origen in self.nodos:
            for vecino, datos_aristas in grafo[origen].items():
                if grafo.is_multigraph():
                    peso = min(
                        float(datos.get("length", datos.get("weight", 1.0)))
                        for datos in datos_aristas.values()
                    )
                else:
                    peso = float(
                        datos_aristas.get("length", datos_aristas.get("weight", 1.0))
                    )
                self.datos[self.indice[origen]][self.indice[vecino]] = peso

    def consultar(self, inicio=0, fin=None):
        if fin is None:
            fin = len(self.nodos)
        inicio = max(0, min(int(inicio), len(self.nodos)))
        fin = max(inicio, min(int(fin), len(self.nodos)))
        seleccion = self.nodos[inicio:fin]
        nombres = [self.identificadores.nombre_nodo(nodo) for nodo in seleccion]
        filas = [
            fila[inicio:fin]
            for fila in self.datos[inicio:fin]
        ]
        return pd.DataFrame(filas, index=nombres, columns=nombres)
