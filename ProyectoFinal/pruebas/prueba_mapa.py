"""Prueba que el mapa conserve el proveedor OpenStreetMap y sus marcadores."""

import os
import unittest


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
        self.assertNotIn("feature_group", contenido)
        self.assertIn("Leaflet", contenido)
        self.assertIn("font:700 9px Arial", contenido)


if __name__ == "__main__":
    unittest.main()
