"""Prueba las cuatro representaciones y sus identificadores."""

import unittest
import networkx as nx
import osmnx as ox
from representaciones.matriz_adyacencia import MatrizAdyacencia
from representaciones.lista_adyacencia import ListaAdyacencia
from representaciones.matriz_incidencia import MatrizIncidencia
from representaciones.lista_incidencia import ListaIncidencia
from modelos.domicilio import Domicilio


class PruebaRepresentaciones(unittest.TestCase):
    def configurar_grafo(self):
        grafo = nx.Graph()
        grafo.add_edge("A", "B", length=12.5)
        grafo.add_edge("B", "C", length=8.0)
        return grafo

    def test_peso_en_representaciones(self):
        grafo = self.configurar_grafo()
        matriz = MatrizAdyacencia(grafo)
        indice_a = matriz.indice["A"]
        indice_b = matriz.indice["B"]
        self.assertEqual(matriz.datos[indice_a][indice_b], 12.5)

        lista = ListaAdyacencia(grafo)
        self.assertIn(("V002", 12.5), lista.consultar_nodo("A"))

    def test_matriz_e_lista_incidencia(self):
        grafo = self.configurar_grafo()
        matriz = MatrizIncidencia(grafo)
        lista = ListaIncidencia(grafo)
        self.assertEqual(len(matriz.aristas), 2)
        self.assertEqual(len(lista.consultar_nodo("A")), 1)
        self.assertEqual(len(lista.consultar_nodo("B")), 2)

    def test_matriz_grafo_real_y_rango_recortado(self):
        grafo = ox.load_graphml("datos/red_vial.graphml")
        matriz = MatrizAdyacencia(grafo)
        tabla = matriz.consultar(0, 20)
        self.assertEqual(tabla.shape, (20, 20))
        self.assertEqual(len(matriz.nodos), grafo.number_of_nodes())

    def test_destinos_usan_identificadores_domicilio(self):
        grafo = nx.Graph()
        grafo.add_edge("nodo_a", "nodo_b", length=10.0)
        domicilio_a = Domicilio("D01", 4.638, -74.068, nodo="nodo_b")
        matriz = MatrizAdyacencia(grafo, [domicilio_a])
        tabla = matriz.consultar()
        self.assertIn("D01", tabla.index)
        self.assertIn("V001", tabla.columns)

        incidencia = MatrizIncidencia(grafo, [domicilio_a])
        tabla_incidencia = incidencia.consultar()
        self.assertIn("A001", tabla_incidencia.columns)


if __name__ == "__main__":
    unittest.main()
