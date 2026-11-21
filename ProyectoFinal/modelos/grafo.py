"""Utilidades orientadas a objetos para comprobar la red vial."""

import networkx as nx


class GrafoModelo:
    def __init__(self, grafo):
        self.grafo = grafo

    def convertir_sin_dirigir(self):
        if self.grafo.is_directed():
            return self.grafo.to_undirected()
        return self.grafo

    def componentes_conectadas(self):
        grafo = self.convertir_sin_dirigir()
        if grafo.is_directed():
            return list(nx.strongly_connected_components(grafo))
        return list(nx.connected_components(grafo))
