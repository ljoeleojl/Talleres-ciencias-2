"""Prueba continuidad y regreso al depósito de una ruta."""

import unittest
import networkx as nx
from algoritmos.planificador_rutas import construir_ruta
from modelos.domicilio import Domicilio


class PruebaRutas(unittest.TestCase):
    def test_ruta_retorna_al_deposito(self):
        grafo = nx.Graph()
        grafo.add_edge("P", "A", length=3)
        grafo.add_edge("A", "B", length=4)
        grafo.add_edge("B", "P", length=5)
        domicilios = [
            Domicilio("D1", 0, 0, nodo="A"),
            Domicilio("D2", 0, 0, nodo="B"),
        ]
        ruta, distancia = construir_ruta("P", domicilios, grafo)
        self.assertEqual(ruta[0], "P")
        self.assertEqual(ruta[-1], "P")
        self.assertGreater(distancia, 0)


if __name__ == "__main__":
    unittest.main()
