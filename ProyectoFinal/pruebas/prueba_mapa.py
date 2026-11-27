"""Prueba que el mapa conserve el proveedor OpenStreetMap y sus marcadores."""

import os
import tempfile
import types
import unittest
import networkx as nx

from modelos.deposito import Deposito
from modelos.domicilio import Domicilio
from modelos.vehiculo import Vehiculo
from visualizacion.mapa import GeneradorMapa

class PruebaMapa(unittest.TestCase):
    def test_mapa_no_utiliza_teselas_osm_bloqueadas(self):
        ruta = os.path.join("resultados", "mapa_logistica.html")
        self.assertTrue(os.path.exists(ruta), "El mapa HTML no existe.")
        with open(ruta, "r", encoding="utf-8") as archivo:
            contenido = archivo.read()
        self.assertIn("tile.openstreetmap.de", contenido)
        self.assertNotIn("tile.openstreetmap.org", contenido)
        self.assertNotIn("basemaps.cartocdn.com", contenido)
        self.assertNotIn("server.arcgisonline.com", contenido)
        self.assertNotIn("teselas-dinamicas", contenido)
        self.assertNotIn("createPane", contenido)
        self.assertIn("Leaflet", contenido)
        self.assertIn("font:700 9px Arial", contenido)

    def test_mapa_permite_ocultar_y_mostrar_cada_zona(self):
        with tempfile.TemporaryDirectory() as carpeta_resultados:
            configuracion = types.SimpleNamespace(
                nombre_deposito="Depósito",
                carpeta_resultados=carpeta_resultados,
                poligono_sector={
                    "sur": 4.0,
                    "norte": 4.01,
                    "oeste": -74.01,
                    "este": -74.0,
                },
            )
            grafo = nx.MultiDiGraph()
            grafo.add_node(1, y=4.005, x=-74.005)
            grafo.add_node(2, y=4.006, x=-74.006)
            grafo.add_node(3, y=4.004, x=-74.004)
            grafo.add_edge(1, 2, length=100.0)
            grafo.add_edge(2, 1, length=100.0)
            grafo.add_edge(1, 3, length=100.0)
            grafo.add_edge(3, 1, length=100.0)

            domicilio_a = Domicilio("D01", 4.006, -74.006, nodo=2)
            domicilio_b = Domicilio("D02", 4.004, -74.004, nodo=3)
            vehiculo_a = Vehiculo("V1", 0, "#1f77b4")
            vehiculo_a.domicilios = [domicilio_a]
            vehiculo_a.ruta_nodos = [1, 2, 1]
            vehiculo_b = Vehiculo("V2", 1, "#ff7f0e")
            vehiculo_b.domicilios = [domicilio_b]
            vehiculo_b.ruta_nodos = [1, 3, 1]

            GeneradorMapa(configuracion).generar_mapa(
                grafo,
                (Deposito("Depósito", 4.005, -74.005), [domicilio_a, domicilio_b]),
                {
                    "domicilios": [domicilio_a, domicilio_b],
                    "vehiculos": [vehiculo_a, vehiculo_b],
                    "asignacion_balanceada": {"D01": 0, "D02": 1},
                },
            )

            ruta_mapa = os.path.join(carpeta_resultados, "mapa_logistica.html")
            with open(ruta_mapa, "r", encoding="utf-8") as archivo:
                contenido = archivo.read()

            self.assertIn("Zona 0 - V1", contenido)
            self.assertIn("Zona 1 - V2", contenido)
            self.assertIn("layer_control", contenido)
            self.assertIn("feature_group", contenido)


if __name__ == "__main__":
    unittest.main()
