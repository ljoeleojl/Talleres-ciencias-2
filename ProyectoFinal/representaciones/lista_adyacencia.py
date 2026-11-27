"""Lista de vecinos y pesos asociada a cada vértice."""

from representaciones.identificadores import IdentificadoresRepresentacion


class ListaAdyacencia:
    def __init__(self, grafo, domicilios=None):
        self.grafo = grafo
        self.identificadores = IdentificadoresRepresentacion(grafo, domicilios)
        self.lista = {}
        for nodo in grafo.nodes():
            vecinos = []
            for vecino, datos_aristas in grafo[nodo].items():
                if grafo.is_multigraph():
                    datos_conexion = min(
                        datos_aristas.values(),
                        key=lambda datos: float(
                            datos.get("length", datos.get("weight", 1.0))
                        ),
                    )
                else:
                    datos_conexion = datos_aristas

                peso = float(
                    datos_conexion.get(
                        "length", datos_conexion.get("weight", 1.0)
                    )
                )
                nombre_vecino = self.identificadores.nombre_nodo(vecino)
                if "vehiculo" in datos_conexion:
                    vecinos.append((
                        nombre_vecino,
                        peso,
                        datos_conexion["vehiculo"],
                        datos_conexion.get("calles", ()),
                    ))
                else:
                    vecinos.append((nombre_vecino, peso))
            self.lista[nodo] = vecinos

    def consultar_nodo(self, nodo):
        if nodo not in self.lista:
            raise KeyError("El nodo no existe en el grafo.")
        return self.lista[nodo]
