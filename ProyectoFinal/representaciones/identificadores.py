"""Convierte identificadores técnicos de OSM en IDs legibles."""


class IdentificadoresRepresentacion:
    def __init__(self, grafo, domicilios=None):
        self.grafo = grafo
        self.nombres_nodos = {}

        destinos = {}
        if domicilios:
            for domicilio in domicilios:
                destinos[domicilio.nodo] = domicilio.identificador
                destinos[domicilio.identificador] = domicilio.identificador

        contador_vertices = 1
        for nodo in grafo.nodes():
            if nodo in destinos:
                self.nombres_nodos[nodo] = destinos[nodo]
            else:
                self.nombres_nodos[nodo] = f"V{contador_vertices:03d}"
                contador_vertices += 1

        self.nombres_aristas = {}
        for indice, arista in enumerate(
            grafo.edges(keys=True, data=True)
            if grafo.is_multigraph()
            else grafo.edges(data=True)
        ):
            if grafo.is_multigraph():
                origen, destino, clave, datos = arista
                clave_arista = (origen, destino, clave)
            else:
                origen, destino, datos = arista
                clave_arista = (origen, destino)
            self.nombres_aristas[clave_arista] = f"A{indice + 1:03d}"

    def nombre_nodo(self, nodo):
        return self.nombres_nodos[nodo]

    def nombre_arista(self, origen, destino, clave=None):
        if clave is not None:
            clave_arista = (origen, destino, clave)
            if clave_arista in self.nombres_aristas:
                return self.nombres_aristas[clave_arista]
            clave_arista = (destino, origen, clave)
            if clave_arista in self.nombres_aristas:
                return self.nombres_aristas[clave_arista]
        clave_arista = (origen, destino)
        if clave_arista in self.nombres_aristas:
            return self.nombres_aristas[clave_arista]
        return self.nombres_aristas[(destino, origen)]
