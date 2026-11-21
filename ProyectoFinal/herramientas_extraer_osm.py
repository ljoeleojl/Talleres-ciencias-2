"""Herramienta auxiliar para extraer vías OSM de un PBF o archivo OSM."""

import sys
import osmium


SUR = 4.6357
NORTE = 4.6422
OESTE = -74.0712
ESTE = -74.0639


class RecolectorSector(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.nodos_sector = set()
        self.vias_sector = {}

    def node(self, nodo):
        latitud = nodo.location.lat
        longitud = nodo.location.lon
        if SUR <= latitud <= NORTE and OESTE <= longitud <= ESTE:
            self.nodos_sector.add(nodo.id)

    def way(self, via):
        if via.tags.get("highway") is None:
            return
        referencias = [nodo.ref for nodo in via.nodes]
        if any(referencia in self.nodos_sector for referencia in referencias):
            self.vias_sector[via.id] = set(referencias)


class EscritorSector(osmium.SimpleHandler):
    def __init__(self, escritor, vias):
        super().__init__()
        self.escritor = escritor
        self.vias = vias
        self.referencias = set()
        for referencias in vias.values():
            self.referencias.update(referencias)

    def node(self, nodo):
        if nodo.id in self.referencias:
            self.escritor.add_node(nodo)

    def way(self, via):
        if via.id in self.vias:
            self.escritor.add_way(via)


def principal(ruta_pbf, ruta_salida):
    recolector = RecolectorSector()
    recolector.apply_file(ruta_pbf)
    print(f"Nodos OSM dentro del sector: {len(recolector.nodos_sector)}")
    print(f"Vías candidatas: {len(recolector.vias_sector)}")
    if not recolector.vias_sector:
        raise RuntimeError("No se encontraron vías dentro del sector.")

    escritor = osmium.SimpleWriter(ruta_salida)
    escritor_sector = EscritorSector(escritor, recolector.vias_sector)
    escritor_sector.apply_file(ruta_pbf)
    escritor.close()
    print(f"Sector OSM escrito en {ruta_salida}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Uso: python herramientas_extraer_osm.py entrada.pbf salida.osm")
        raise SystemExit(1)
    principal(sys.argv[1], sys.argv[2])
