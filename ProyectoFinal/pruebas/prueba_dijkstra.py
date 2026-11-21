"""Prueba Dijkstra, camino mínimo y ausencia de ruta."""

import unittest
import networkx as nx
from algoritmos.dijkstra import dijkstra


class PruebaDijkstra(unittest.TestCase):
    def configurar_grafo(self):
        grafo = nx.Graph()
        grafo.add_edge("A", "B", length=4)
        grafo.add_edge("B", "C", length=2)
        grafo.add_edge("A", "C", length=10)
        grafo.add_edge("C", "D", length=3)
        return grafo

    def test_camino_minimo_y_reconstruccion(self):
        grafo = self.configurar_grafo()
        distancia, camino = dijkstra(grafo, "A", "D")
        self.assertEqual(distancia, 9)
        self.assertEqual(camino, ["A", "B", "C", "D"])

    def test_sin_camino(self):
        grafo = nx.Graph()
        grafo.add_edge("A", "B", length=2)
        grafo.add_node("Z")
        distancia, camino = dijkstra(grafo, "A", "Z")
        self.assertIsNone(distancia)
        self.assertEqual(camino, [])


if __name__ == "__main__":
    unittest.main()
