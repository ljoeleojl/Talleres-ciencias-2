"""Genera el mapa interactivo con Folium y las capas de la operación."""

import os
import folium


class GeneradorMapa:
    """Construye las capas de calles, depósito, domicilios y rutas."""
    def __init__(self, configuracion):
        self.configuracion = configuracion

    def generar_mapa(self, grafo, datos_deposito, resultado):
        depositado, _ = datos_deposito
        centro = [depositado.latitud, depositado.longitud]
        mapa = folium.Map(
            location=centro,
            zoom_start=15,
            tiles="https://tile.openstreetmap.de/{z}/{x}/{y}.png",
            attr='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; <a href="https://openstreetmap.de/">OSM Deutschland</a>',
            min_zoom=12,
            max_zoom=20,
            prefer_canvas=True,
        )
        mapa.get_root().header.add_child(folium.Element(
            "<style>"
            ".leaflet-container{background:#eef1f4 !important;}"
            ".leaflet-tile-pane{opacity:1 !important;}"
            "</style>"
        ))
        mapa.fit_bounds([
            [self.configuracion.poligono_sector["sur"], self.configuracion.poligono_sector["oeste"]],
            [self.configuracion.poligono_sector["norte"], self.configuracion.poligono_sector["este"]],
        ])

        for origen, destino, datos_aristas in grafo.edges(data=True):
            coords = []
            if "geometry" in datos_aristas:
                coords = [(punto[1], punto[0]) for punto in datos_aristas["geometry"].coords]
            else:
                coords = [
                    (grafo.nodes[origen]["y"], grafo.nodes[origen]["x"]),
                    (grafo.nodes[destino]["y"], grafo.nodes[destino]["x"]),
                ]
            folium.PolyLine(
                [(lat, lon) for lon, lat in coords],
                color="#7e8791",
                weight=2.2,
                opacity=0.82,
            ).add_to(mapa)

        folium.Marker(
            centro,
            tooltip=self.configuracion.nombre_deposito,
            popup="Depósito central",
            icon=folium.Icon(color="black", icon="shopping-cart", prefix="fa"),
        ).add_to(mapa)

        # Cada zona agrupa domicilios y recorrido para poder ocultarlos juntos.
        capas_zona = {}
        for vehiculo in resultado["vehiculos"]:
            capa = folium.FeatureGroup(
                name=f"Zona {vehiculo.zona} - {vehiculo.identificador}",
                show=True,
                overlay=True,
                control=True,
            )
            capa.add_to(mapa)
            capas_zona[vehiculo.zona] = capa

        colores = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"]
        asignacion = resultado["asignacion_balanceada"]
        for domicilio in resultado["domicilios"]:
            zona = asignacion[domicilio.identificador]
            capa_zona = capas_zona[zona]
            folium.CircleMarker(
                location=[domicilio.latitud, domicilio.longitud],
                radius=10,
                color="#ffffff",
                weight=3,
                fill=True,
                fill_color=colores[zona],
                fill_opacity=1.0,
                tooltip=f"{domicilio.identificador} | Vehículo V{zona + 1} | Zona {zona}",
                popup=folium.Popup(
                    f"<b>Domicilio {domicilio.identificador}</b><br>"
                    f"Vehículo: V{zona + 1}<br>"
                    f"Zona: {zona}<br>"
                    f"Coordenadas: {domicilio.latitud:.6f}, {domicilio.longitud:.6f}",
                    max_width=240,
                ),
            ).add_to(capa_zona)

            etiqueta = folium.DivIcon(
                html=(
                    "<div style=\"font:700 9px Arial;color:#202020;text-align:center;"
                    "line-height:20px;width:20px;height:20px;border-radius:50%;"
                    f"background:{colores[zona]};border:2px solid white;"
                    "box-shadow:0 1px 4px rgba(0,0,0,.55);\">" 
                    f"{domicilio.identificador.replace('D', '')}</div>"
                )
            )
            folium.Marker(
                location=[domicilio.latitud, domicilio.longitud],
                icon=etiqueta,
                tooltip=f"{domicilio.identificador} · Zona {zona}",
            ).add_to(capa_zona)

        for vehiculo in resultado["vehiculos"]:
            coordenadas = []
            for origen, destino in zip(vehiculo.ruta_nodos[:-1], vehiculo.ruta_nodos[1:]):
                datos_aristas = grafo.get_edge_data(origen, destino)
                if datos_aristas:
                    dato = min(datos_aristas.values(), key=lambda item: item.get("length", float("inf")))
                    if "geometry" in dato:
                        puntos = [(punto[1], punto[0]) for punto in dato["geometry"].coords]
                    else:
                        puntos = [
                            (grafo.nodes[origen]["y"], grafo.nodes[origen]["x"]),
                            (grafo.nodes[destino]["y"], grafo.nodes[destino]["x"]),
                        ]
                    if coordenadas and puntos:
                        if (coordenadas[-1][0], coordenadas[-1][1]) == (puntos[0][0], puntos[0][1]):
                            puntos = puntos[1:]
                    coordenadas.extend(puntos)

            if coordenadas:
                folium.PolyLine(coordenadas, color=vehiculo.color, weight=5, opacity=0.9,
                                tooltip=f"{vehiculo.identificador} - Zona {vehiculo.zona}").add_to(
                                    capas_zona[vehiculo.zona]
                                )
            if vehiculo.ruta_nodos:
                inicio = vehiculo.ruta_nodos[0]
                fin = vehiculo.ruta_nodos[-1]
                folium.CircleMarker(
                    [grafo.nodes[inicio]["y"], grafo.nodes[inicio]["x"]],
                    radius=7, color=vehiculo.color, fill=True,
                    fill_color=vehiculo.color, popup=f"{vehiculo.identificador}: inicio",
                ).add_to(capas_zona[vehiculo.zona])
                folium.CircleMarker(
                    [grafo.nodes[fin]["y"], grafo.nodes[fin]["x"]],
                    radius=7, color=vehiculo.color, fill=True,
                    fill_color=vehiculo.color, popup=f"{vehiculo.identificador}: fin",
                ).add_to(capas_zona[vehiculo.zona])

        folium.LayerControl(position="topright", collapsed=False).add_to(mapa)
        leyenda = "<div style='position:fixed;bottom:20px;left:20px;z-index:9999;background:white;padding:10px;'>"
        leyenda += "<b>Leyenda</b><br>"
        leyenda += "&#9632; Depósito negro<br>"
        for indice, vehiculo in enumerate(resultado["vehiculos"]):
            leyenda += f"<span style='color:{vehiculo.color}'>&#9632;</span> {vehiculo.identificador} - Zona {vehiculo.zona}<br>"
        leyenda += "</div>"
        mapa.get_root().html.add_child(folium.Element(leyenda))

        ruta = os.path.join(self.configuracion.carpeta_resultados, "mapa_logistica.html")
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        mapa.save(ruta)
