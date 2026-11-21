"""Lista de vecinos y pesos asociada a cada vértice."""

from representaciones.identificadores import IdentificadoresRepresentacion


class ListaAdyacencia:
    def __init__(self, grafo, domicilios=None):
        self.grafo = grafo
        self.identificadores = IdentificadoresRepresentacion(grafo, domicilios)
        self.lista = {}
        for nodo in grafo.nodes():
            vecinos = []
            for vecino, datos_aristas in grafo[nodo].items():
                if grafo.is_multigraph():
                    peso = min(
                        float(datos.get("length", datos.get("weight", 1.0)))
                        for datos in datos_aristas.values()
                    )
                else:
                    peso = float(
                        datos_aristas.get("length", datos_aristas.get("weight", 1.0))
                    )
                vecinos.append((self.identificadores.nombre_nodo(vecino), peso))
            self.lista[nodo] = vecinos

    def consultar_nodo(self, nodo):
        if nodo not in self.lista:
            raise KeyError("El nodo no existe en el grafo.")
        return self.lista[nodo]
