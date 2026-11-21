"""Prueba el grafo de conflictos y el balanceo de zonas."""

import unittest
import networkx as nx
from algoritmos.coloreado_greedy import construir_grafo_conflictos, coloreado_greedy
from algoritmos.balanceo import balancear_asignacion
from modelos.domicilio import Domicilio


class PruebaColoreado(unittest.TestCase):
    def test_restriccion_y_balanceo(self):
        """Comprueba conflicto entre vecinos y diferencia de carga máxima."""
        domicilios = [
            Domicilio("D1", 4.6380, -74.0680),
            Domicilio("D2", 4.6381, -74.0681),
            Domicilio("D3", 4.6400, -74.0680),
        ]
        conflictos = construir_grafo_conflictos(domicilios, 220)
        asignacion = coloreado_greedy(conflictos, cantidad_zonas=2)
        asignacion = balancear_asignacion(asignacion, conflictos, {}, 2)
        for origen, destino in conflictos.edges():
            self.assertNotEqual(asignacion[origen], asignacion[destino])
        cargas = [list(asignacion.values()).count(zona) for zona in range(2)]
        self.assertLessEqual(abs(cargas[0] - cargas[1]), 1)


if __name__ == "__main__":
    unittest.main()
