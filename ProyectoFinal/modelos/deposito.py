"""Modelo del establecimiento que funciona como depósito central."""


class Deposito:
    def __init__(self, nombre, latitud, longitud):
        self.nombre = nombre
        self.latitud = float(latitud)
        self.longitud = float(longitud)
        self.nodo = None

    def coordenadas(self):
        return (self.latitud, self.longitud)
