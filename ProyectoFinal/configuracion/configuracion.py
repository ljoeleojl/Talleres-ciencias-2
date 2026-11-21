"""Parámetros geográficos, operativos y de rutas del proyecto."""

import os


class Configuracion:
    def __init__(self):
        self.barrio = "Teusaquillo"
        self.localidad = "Teusaquillo"
        self.centro = (4.6389439, -74.0677174)
        self.distancia_descarga_metros = 700
        self.poligono_sector = {
            "sur": 4.6357,
            "norte": 4.6422,
            "oeste": -74.0712,
            "este": -74.0639,
        }
        self.nombre_deposito = "Éxito Carrera 15"
        self.cantidad_vehiculos = 4
        self.cantidad_domicilios = 40
        self.distancia_conflicto_metros = 220
        self.velocidad_promedio_kmh = 22.0
        self.semilla = 2026
        self.carpeta_raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.carpeta_datos = os.path.join(self.carpeta_raiz, "datos")
        self.carpeta_resultados = os.path.join(self.carpeta_raiz, "resultados")
        self.archivo_grafo = os.path.join(self.carpeta_datos, "red_vial.graphml")
        self.archivo_domicilios = os.path.join(self.carpeta_datos, "domicilios.json")
