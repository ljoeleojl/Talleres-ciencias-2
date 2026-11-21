"""Modelo de una zona de reparto con su identificador y color."""


class Zona:
    def __init__(self, identificador, color):
        self.identificador = identificador
        self.color = color
        self.domicilios = []
