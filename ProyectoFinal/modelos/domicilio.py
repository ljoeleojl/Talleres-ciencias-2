"""Modelo de un domicilio asociado a un nodo vial real."""


class Domicilio:
    def __init__(self, identificador, latitud, longitud, nodo=None, simulada=True):
        self.identificador = identificador
        self.latitud = float(latitud)
        self.longitud = float(longitud)
        self.nodo = nodo
        self.simulada = simulada

    def coordenadas(self):
        return (self.latitud, self.longitud)
