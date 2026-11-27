"""Lista de aristas incidentes a cada vértice."""

from representaciones.identificadores import IdentificadoresRepresentacion


class ListaIncidencia:
    def __init__(self, grafo, domicilios=None):
        self.grafo = grafo
        self.identificadores = IdentificadoresRepresentacion(grafo, domicilios)
        self.lista = {nodo: [] for nodo in grafo.nodes()}
        for indice, arista in enumerate(grafo.edges(keys=True, data=True) if grafo.is_multigraph() else grafo.edges(data=True)):
            if grafo.is_multigraph():
                origen, destino, clave, datos = arista
                nombre_arista = self.identificadores.nombre_arista(origen, destino, clave)
            else:
                origen, destino, datos = arista
                nombre_arista = self.identificadores.nombre_arista(origen, destino)
            peso = float(datos.get("length", datos.get("weight", 1.0)))
            entrada = {
                "id": nombre_arista,
                "origen": self.identificadores.nombre_nodo(origen),
                "destino": self.identificadores.nombre_nodo(destino),
                "peso": peso,
            }
            if "vehiculo" in datos:
                entrada["vehiculo"] = datos["vehiculo"]
                entrada["calles"] = datos.get("calles", ())
            self.lista[origen].append(entrada)
            if destino != origen:
                self.lista[destino].append(entrada)

    def consultar_nodo(self, nodo):
        if nodo not in self.lista:
            raise KeyError("El nodo no existe en el grafo.")
        return self.lista[nodo]
