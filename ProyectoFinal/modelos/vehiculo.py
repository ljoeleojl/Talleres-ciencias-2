"""Modelo operativo de un vehículo y su recorrido asignado."""


class Vehiculo:
    def __init__(self, identificador, zona, color):
        self.identificador = identificador
        self.zona = zona
        self.color = color
        self.domicilios = []
        self.ruta_nodos = []
        self.distancia_metros = 0.0
