"""Prueba las cuatro representaciones y sus identificadores."""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
import networkx as nx
import osmnx as ox
import pandas as pd
from representaciones.matriz_adyacencia import MatrizAdyacencia
from representaciones.lista_adyacencia import ListaAdyacencia
from representaciones.matriz_incidencia import MatrizIncidencia
from representaciones.lista_incidencia import ListaIncidencia
from modelos.domicilio import Domicilio
from modelos.vehiculo import Vehiculo
from servicios.gestor_representaciones import GestorRepresentaciones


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

    def test_representacion_de_zona_incluye_tramos_de_ruta(self):
        grafo = nx.MultiDiGraph()
        grafo.add_edge("deposito", "nodo_a", length=10.0, name="Calle de ida")
        grafo.add_edge("nodo_a", "deposito", length=10.0, name="Calle de vuelta")
        grafo.add_edge("nodo_a", "nodo_b", length=10.0, name="Calle 1")
        grafo.add_edge("nodo_b", "nodo_c", length=10.0, name="Calle 2")
        grafo.add_edge("nodo_c", "nodo_b", length=10.0, name="Calle 2")
        grafo.add_edge("nodo_b", "nodo_a", length=10.0, name="Calle 1")

        domicilio_a = Domicilio("D01", 4.638, -74.068, nodo="nodo_a")
        domicilio_b = Domicilio("D02", 4.639, -74.067, nodo="nodo_c")
        vehiculo = Vehiculo("V1", 0, "#000000")
        vehiculo.secuencia_domicilios = ["D01", "D02"]
        gestor = GestorRepresentaciones(
            grafo,
            [domicilio_a, domicilio_b],
            [vehiculo],
        )
        grafo_rutas = gestor.grafo_rutas

        self.assertEqual(set(grafo_rutas.nodes()), {"D01", "D02"})
        self.assertEqual(grafo_rutas.number_of_edges(), 1)
        self.assertEqual(grafo_rutas["D01"]["D02"]["length"], 20.0)
        self.assertEqual(
            grafo_rutas["D01"]["D02"]["calles"],
            ("Calle 1", "Calle 2"),
        )

        matriz_adyacencia = MatrizAdyacencia(grafo_rutas, [domicilio_a, domicilio_b])
        tabla_adyacencia = matriz_adyacencia.consultar()
        self.assertEqual(tabla_adyacencia.loc["D01", "D02"], 20.0)
        self.assertEqual(list(tabla_adyacencia.index), ["D01", "D02"])

        matriz_incidencia = MatrizIncidencia(grafo_rutas, [domicilio_a, domicilio_b])
        tabla_incidencia = matriz_incidencia.consultar()
        self.assertEqual(list(tabla_incidencia.index), ["D01", "D02"])
        self.assertIn("A001 V1:D01>D02", tabla_incidencia.columns)
        self.assertEqual(tabla_incidencia.iloc[:, 0].tolist(), [-1, 1])

        lista_incidencia = ListaIncidencia(
            grafo_rutas,
            [domicilio_a, domicilio_b],
        )
        arista_lista = lista_incidencia.consultar_nodo("D01")[0]
        self.assertEqual(arista_lista["origen"], "D01")
        self.assertEqual(arista_lista["destino"], "D02")
        self.assertEqual(arista_lista["calles"], ("Calle 1", "Calle 2"))

        salida = io.StringIO()

        with patch("builtins.input", side_effect=["0", "2"]):
            with redirect_stdout(salida):
                gestor.consultar_zona(
                    [domicilio_a, domicilio_b],
                    {"D01": 0, "D02": 0},
                )

        texto = salida.getvalue()
        self.assertIn("2 domicilios y 1 conexión de ruta", texto)
        self.assertIn("D01: [('D02', 20.0, 'V1', ('Calle 1', 'Calle 2'))]", texto)
        self.assertIn("D02: []", texto)
        self.assertNotIn("V001", texto)
        self.assertNotIn("V002", texto)

    def test_matriz_se_muestra_en_bloques_sin_omitir_domicilios(self):
        identificadores = [f"D{indice:02d}" for indice in range(1, 41)]
        tabla = pd.DataFrame(
            [[0.0] * 40 for _ in range(40)],
            index=identificadores,
            columns=identificadores,
        )

        texto = GestorRepresentaciones._formatear_matriz_en_bloques(
            tabla,
            columnas_por_bloque=8,
            titulo="Matriz de adyacencia",
        )

        for identificador in identificadores:
            self.assertIn(identificador, texto)
        self.assertIn("bloque 1/5", texto)
        self.assertIn("bloque 5/5", texto)
        self.assertLessEqual(
            max(len(linea) for linea in texto.splitlines()),
            120,
        )


if __name__ == "__main__":
    unittest.main()
