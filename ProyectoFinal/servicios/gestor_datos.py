"""Carga local o descarga de OSM, validación y generación de domicilios."""

import json
import os
import random
import math
import osmnx as ox
import networkx as nx

from modelos.deposito import Deposito
from modelos.domicilio import Domicilio


class GestorDatos:
    """Carga datos locales, valida el grafo y crea o conserva domicilios."""
    def __init__(self, configuracion):
        self.configuracion = configuracion

    def cargar_o_descargar(self):
        if os.path.exists(self.configuracion.archivo_grafo):
            grafo = ox.load_graphml(self.configuracion.archivo_grafo)
        else:
            sector_osm = os.path.join(self.configuracion.carpeta_datos, "teusaquillo_sector.osm")
            if os.path.exists(sector_osm):
                grafo = ox.graph_from_xml(sector_osm, simplify=True)
            else:
                grafo = self.descargar_red()
            os.makedirs(self.configuracion.carpeta_datos, exist_ok=True)
            ox.save_graphml(grafo, filepath=self.configuracion.archivo_grafo)

        grafo = self.validar_grafo(grafo)
        depositado = Deposito(
            self.configuracion.nombre_deposito,
            self.configuracion.centro[0],
            self.configuracion.centro[1],
        )
        depositado.nodo = ox.distance.nearest_nodes(
            grafo, depositado.longitud, depositado.latitud
        )

        domicilios = self.cargar_o_generar_domicilios(grafo)
        return grafo, (depositado, domicilios)

    def descargar_red(self):
        try:
            ox.settings.timeout = 120
            grafo = ox.graph_from_point(
                self.configuracion.centro,
                dist=self.configuracion.distancia_descarga_metros,
                network_type="drive",
            )
            return grafo
        except Exception as error:
            raise RuntimeError(
                "No se pudo descargar la red vial desde Overpass/OpenStreetMap. "
                "Comprueba tu conexión o usa datos locales."
            ) from error

    def validar_grafo(self, grafo):
        if grafo.number_of_nodes() == 0 or grafo.number_of_edges() == 0:
            raise RuntimeError("El grafo cargado no contiene calles.")
        grafo_sin_dirigir = grafo.to_undirected()
        componentes = list(nx.connected_components(grafo_sin_dirigir))
        if len(componentes) == 0:
            raise RuntimeError("El grafo no contiene componentes conectados.")
        componente_principal = max(componentes, key=len)
        grafo_conectado = grafo_sin_dirigir.subgraph(componente_principal).copy()
        if grafo.is_directed():
            grafo_conectado = grafo_conectado.to_directed()
        for origen, destino, datos in grafo_conectado.edges(data=True):
            if "length" not in datos:
                latitud_origen = float(grafo_conectado.nodes[origen]["y"])
                longitud_origen = float(grafo_conectado.nodes[origen]["x"])
                latitud_destino = float(grafo_conectado.nodes[destino]["y"])
                longitud_destino = float(grafo_conectado.nodes[destino]["x"])
                radio_tierra = 6371000.0
                phi_origen = math.radians(latitud_origen)
                phi_destino = math.radians(latitud_destino)
                delta_phi = math.radians(latitud_destino - latitud_origen)
                delta_longitud = math.radians(longitud_destino - longitud_origen)
                a = (
                    math.sin(delta_phi / 2) ** 2
                    + math.cos(phi_origen)
                    * math.cos(phi_destino)
                    * math.sin(delta_longitud / 2) ** 2
                )
                datos["length"] = 2 * radio_tierra * math.asin(min(1.0, math.sqrt(a)))
        return grafo_conectado

    def cargar_o_generar_domicilios(self, grafo):
        if os.path.exists(self.configuracion.archivo_domicilios):
            with open(self.configuracion.archivo_domicilios, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        else:
            datos = self.generar_domicilios_sobre_vias(grafo)
            with open(self.configuracion.archivo_domicilios, "w", encoding="utf-8") as archivo:
                json.dump(datos, archivo, ensure_ascii=False, indent=2)

        domicilios = []
        for item in datos:
            nodo = ox.distance.nearest_nodes(
                grafo, item["longitud"], item["latitud"]
            )
            domiciliado = Domicilio(
                item["identificador"],
                item["latitud"],
                item["longitud"],
                nodo=nodo,
                simulada=item.get("simulada", True),
            )
            domicilios.append(domiciliado)
        return domicilios

    def generar_domicilios_sobre_vias(self, grafo):
        p = self.configuracion.poligono_sector
        candidatos = []
        for nodo, datos in grafo.nodes(data=True):
            latitud = float(datos["y"])
            longitud = float(datos["x"])
            if p["sur"] <= latitud <= p["norte"] and p["oeste"] <= longitud <= p["este"]:
                candidatos.append((nodo, latitud, longitud))

        if len(candidatos) < self.configuracion.cantidad_domicilios:
            raise RuntimeError(
                f"Solo hay {len(candidatos)} nodos dentro del sector; "
                "no se pueden generar 30-50 domicilios conectados."
            )

        aleatorio = random.Random(self.configuracion.semilla)
        seleccion = aleatorio.sample(candidatos, len(candidatos))
        seleccion.sort(key=lambda item: (item[1], item[2]))

        indice = 0
        datos = []
        for nodo, latitud, longitud in seleccion:
            if indice >= self.configuracion.cantidad_domicilios:
                break
            datos.append({
                "identificador": f"D{indice + 1:02d}",
                "latitud": latitud,
                "longitud": longitud,
                "nodo": nodo,
                "simulada": True,
                "descripcion": "Domicilio simulado sobre vía real de OSM",
            })
            indice += 1
        return datos
