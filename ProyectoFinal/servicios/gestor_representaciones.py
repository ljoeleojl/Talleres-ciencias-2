"""Presenta las cuatro representaciones de la red completa y por zona."""

import networkx as nx
from representaciones.matriz_adyacencia import MatrizAdyacencia
from representaciones.lista_adyacencia import ListaAdyacencia
from representaciones.matriz_incidencia import MatrizIncidencia
from representaciones.lista_incidencia import ListaIncidencia


class GestorRepresentaciones:
    """Convierte el grafo real a las consultas solicitadas por el usuario."""
    def __init__(self, grafo, domicilios=None):
        self.grafo = grafo
        self.domicilios = domicilios or []

    def consultar(self, tipo, grafo=None):
        grafo = grafo or self.grafo
        if tipo == "adyacencia_matriz":
            if grafo.number_of_nodes() == 0:
                return "El subgrafo no contiene nodos."
            tabla = MatrizAdyacencia(grafo, self.domicilios).consultar(0, 20)
            return tabla.to_string()
        if tipo == "adyacencia_lista":
            lista = ListaAdyacencia(grafo, self.domicilios)
            nodos = list(grafo.nodes())[:20]
            if not nodos:
                return "El subgrafo no contiene nodos."
            return "\n".join(
                f"{lista.identificadores.nombre_nodo(nodo)}: {lista.consultar_nodo(nodo)}"
                for nodo in nodos
            )
        if tipo == "incidencia_matriz":
            if grafo.number_of_nodes() == 0:
                return "El subgrafo no contiene nodos."
            tabla = MatrizIncidencia(grafo, self.domicilios).consultar(0, 20)
            return tabla.to_string()
        if tipo == "incidencia_lista":
            lista = ListaIncidencia(grafo, self.domicilios)
            nodos = list(grafo.nodes())[:20]
            if not nodos:
                return "El subgrafo no contiene nodos."
            return "\n".join(
                f"{lista.identificadores.nombre_nodo(nodo)}: {lista.consultar_nodo(nodo)}"
                for nodo in nodos
            )
        raise ValueError("Tipo de representación no reconocido.")

    def consultar_zona(self, domicilios, asignacion):
        print("\nZonas disponibles:")
        colores = sorted(set(asignacion.values()))
        for color in colores:
            print(f"- Zona {color}")
        seleccion = input("Seleccione el número de zona: ").strip()
        if not seleccion.isdigit():
            print("Selección inválida.")
            return
        zona = int(seleccion)
        if zona not in colores:
            print("La zona seleccionada no existe.")
            return
        nodos = [domicilio.nodo for domicilio in domicilios if asignacion[domicilio.identificador] == zona]
        subgrafo = self.grafo.subgraph(set(nodos))
        print(f"\nSubgrafo zona {zona}: {subgrafo.number_of_nodes()} nodos incluidos")
        print("Representaciones disponibles:")
        print("1. Matriz de adyacencia")
        print("2. Lista de adyacencia")
        print("3. Matriz de incidencia")
        print("4. Lista de incidencia")
        opcion = input("Seleccione una opción: ").strip()
        tipos = {
            "1": "adyacencia_matriz",
            "2": "adyacencia_lista",
            "3": "incidencia_matriz",
            "4": "incidencia_lista",
        }
        if opcion not in tipos:
            print("Selección inválida.")
            return
        print(self.consultar(tipos[opcion], subgrafo))
