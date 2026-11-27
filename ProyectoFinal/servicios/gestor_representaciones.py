"""Presenta las cuatro representaciones de la red completa y por zona."""

import networkx as nx
from algoritmos.dijkstra import dijkstra
from representaciones.matriz_adyacencia import MatrizAdyacencia
from representaciones.lista_adyacencia import ListaAdyacencia
from representaciones.matriz_incidencia import MatrizIncidencia
from representaciones.lista_incidencia import ListaIncidencia


class GestorRepresentaciones:
    """Construye representaciones compactas de las rutas entre domicilios."""

    def __init__(self, grafo, domicilios=None, vehiculos=None):
        """Conserva la red vial y prepara el grafo condensado de rutas."""
        self.grafo = grafo
        self.domicilios = domicilios or []
        self.grafo_rutas = (
            self._construir_grafo_rutas(vehiculos)
            if vehiculos is not None
            else None
        )

    def _nombres_calles(self, camino):
        """Obtiene los nombres OSM de las calles que forman un camino."""
        nombres = []
        for origen, destino in zip(camino, camino[1:]):
            datos = self.grafo.get_edge_data(origen, destino)
            if self.grafo.is_multigraph():
                datos = min(
                    datos.values(),
                    key=lambda arista: float(
                        arista.get("length", arista.get("weight", 1.0))
                    ),
                )
            nombre = datos.get("name")
            if isinstance(nombre, str):
                nombres.append(nombre)
            elif nombre:
                nombres.extend(str(item) for item in nombre)
        return tuple(dict.fromkeys(nombres)) or ("Vía sin nombre en OSM",)

    def _construir_grafo_rutas(self, vehiculos):
        """Condensa cada tramo vial entre entregas consecutivas en una arista."""
        domicilios_por_id = {
            domicilio.identificador: domicilio for domicilio in self.domicilios
        }
        zonas_por_domicilio = {
            identificador: vehiculo.zona
            for vehiculo in vehiculos
            for identificador in vehiculo.secuencia_domicilios
        }
        grafo_rutas = nx.DiGraph(tipo="rutas_entre_domicilios")

        # Los nodos de esta vista son exclusivamente domicilios, no cruces viales.
        for domicilio in self.domicilios:
            grafo_rutas.add_node(
                domicilio.identificador,
                latitud=domicilio.latitud,
                longitud=domicilio.longitud,
                zona=zonas_por_domicilio.get(domicilio.identificador),
            )

        # Cada conexión sigue el orden final de entregas de un solo vehículo.
        for vehiculo in vehiculos:
            secuencia = vehiculo.secuencia_domicilios
            for origen_id, destino_id in zip(secuencia, secuencia[1:]):
                try:
                    domicilio_origen = domicilios_por_id[origen_id]
                    domicilio_destino = domicilios_por_id[destino_id]
                except KeyError as error:
                    raise RuntimeError(
                        "La secuencia de ruta contiene un domicilio desconocido."
                    ) from error

                distancia, camino = dijkstra(
                    self.grafo,
                    domicilio_origen.nodo,
                    domicilio_destino.nodo,
                )
                if distancia is None:
                    raise RuntimeError(
                        f"No existe camino vial entre {origen_id} y {destino_id}."
                    )

                grafo_rutas.add_edge(
                    origen_id,
                    destino_id,
                    length=distancia,
                    vehiculo=vehiculo.identificador,
                    zona=vehiculo.zona,
                    calles=self._nombres_calles(camino),
                    camino_osm=tuple(camino),
                )

        return grafo_rutas

    @staticmethod
    def _formatear_matriz_en_bloques(tabla, columnas_por_bloque, titulo):
        """Divide columnas anchas en bloques sin omitir filas ni columnas."""
        total_columnas = len(tabla.columns)
        if total_columnas == 0:
            return f"{titulo}\n{tabla.to_string()}"

        cantidad_bloques = (
            total_columnas + columnas_por_bloque - 1
        ) // columnas_por_bloque
        bloques = []
        for numero_bloque, inicio in enumerate(
            range(0, total_columnas, columnas_por_bloque),
            start=1,
        ):
            fin = min(inicio + columnas_por_bloque, total_columnas)
            encabezado = (
                f"{titulo} - bloque {numero_bloque}/{cantidad_bloques}, "
                f"columnas {inicio + 1}-{fin} de {total_columnas}"
            )
            bloques.append(
                f"{encabezado}\n{tabla.iloc[:, inicio:fin].to_string()}"
            )
        return "\n\n".join(bloques)

    def consultar(self, tipo, grafo=None, domicilios=None, limite=20):
        if grafo is None:
            grafo = self.grafo_rutas if self.grafo_rutas is not None else self.grafo
        domicilios = self.domicilios if domicilios is None else domicilios
        if tipo == "adyacencia_matriz":
            if grafo.number_of_nodes() == 0:
                return "El subgrafo no contiene nodos."
            tabla = MatrizAdyacencia(grafo, domicilios).consultar(0, limite)
            return self._formatear_matriz_en_bloques(
                tabla,
                columnas_por_bloque=8,
                titulo="Matriz de adyacencia",
            )
        if tipo == "adyacencia_lista":
            lista = ListaAdyacencia(grafo, domicilios)
            nodos = list(grafo.nodes())
            if limite is not None:
                nodos = nodos[:limite]
            if not nodos:
                return "El subgrafo no contiene nodos."
            return "\n".join(
                f"{lista.identificadores.nombre_nodo(nodo)}: {lista.consultar_nodo(nodo)}"
                for nodo in nodos
            )
        if tipo == "incidencia_matriz":
            if grafo.number_of_nodes() == 0:
                return "El subgrafo no contiene nodos."
            tabla = MatrizIncidencia(grafo, domicilios).consultar(0, limite)
            return self._formatear_matriz_en_bloques(
                tabla,
                columnas_por_bloque=5,
                titulo="Matriz de incidencia",
            )
        if tipo == "incidencia_lista":
            lista = ListaIncidencia(grafo, domicilios)
            nodos = list(grafo.nodes())
            if limite is not None:
                nodos = nodos[:limite]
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
        if self.grafo_rutas is None:
            raise RuntimeError("No se preparó el grafo de rutas entre domicilios.")

        domicilios_zona = [
            domicilio for domicilio in domicilios
            if asignacion[domicilio.identificador] == zona
        ]
        nodos_zona = [domicilio.identificador for domicilio in domicilios_zona]
        subgrafo = self.grafo_rutas.subgraph(nodos_zona).copy()
        if subgrafo.number_of_nodes() == 0:
            print("La zona no contiene domicilios.")
            return

        cantidad_conexiones = subgrafo.number_of_edges()
        texto_conexiones = "conexión" if cantidad_conexiones == 1 else "conexiones"
        print(
            f"\nRepresentación de zona {zona}: "
            f"{subgrafo.number_of_nodes()} domicilios y "
            f"{cantidad_conexiones} {texto_conexiones} de ruta"
        )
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
        print(
            self.consultar(
                tipos[opcion],
                subgrafo,
                domicilios_zona,
                limite=None,
            )
        )
