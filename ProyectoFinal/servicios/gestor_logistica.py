"""Orquesta la asignación de domicilios y la planificación de rutas."""

from algoritmos.coloreado_greedy import construir_grafo_conflictos, coloreado_greedy
from algoritmos.balanceo import balancear_asignacion
from algoritmos.planificador_rutas import construir_ruta, vecino_mas_cercano
from modelos.vehiculo import Vehiculo


COLORES = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"]


class GestorLogistica:
    """Coordina coloreado, balanceo, rutas y comparación de asignaciones.

    Es la capa que transforma la red vial y los domicilios asociados en una
    solución completa de reparto. Utiliza los algoritmos independientes sin
    contener la descarga de datos ni la construcción del HTML del mapa.

    Entrada principal:
        grafo: red vial real de NetworkX con pesos ``length``.
        datos_deposito: tupla ``(deposito, domicilios)``.

    Salida principal:
        Diccionario con depósito, domicilios, vehículos, asignaciones y
        distancias comparativas. Un vehículo contiene entre 10 domicilios
        por zona en la configuración actual y una ruta con regreso al depósito.

    Responsabilidades:
        - Crear el grafo de conflictos por proximidad.
        - Aplicar coloreado greedy y balancear los cuatro vehículos.
        - Planificar un recorrido independiente para cada zona.
        - Construir la asignación básica usada como comparación.
        - Calcular distancias básicas y balanceadas.
    """
    def __init__(self, configuracion):
        """Guarda parámetros comunes como cantidad de vehículos y radio de conflicto."""
        self.configuracion = configuracion

    def resolver(self, grafo, datos_deposito):
        """Genera las zonas, las rutas y los datos comparativos del sistema.

        La asignación balanceada obtiene primero el grafo de conflictos. Los
        colores representan zonas, no etiquetas geográficas fijas. Luego se
        crean los vehículos, se agregan sus domicilios y se calcula cada ruta.

        Después se construye una asignación básica que reparte por índice de
        domicilio. Esta alternativa se usa únicamente como comparación: no
        reemplaza ni modifica la asignación final con coloreado y balanceo.
        """
        depositado, domicilios = datos_deposito

        # Una arista conecta domicilios separados por menos del radio configurado.
        grafo_conflictos = construir_grafo_conflictos(
            domicilios, self.configuracion.distancia_conflicto_metros
        )

        # La primera asignación utiliza el menor color disponible y evita vecinos cercanos.
        asignacion = coloreado_greedy(
            grafo_conflictos,
            cantidad_zonas=self.configuracion.cantidad_vehiculos,
        )

        # La segunda fase conserva conflictos y mueve carga hacia zonas con menos domicilios.
        asignacion = balancear_asignacion(
            asignacion,
            grafo_conflictos,
            {domicilio.identificador: domicilio for domicilio in domicilios},
            self.configuracion.cantidad_vehiculos,
        )

        # Los colores se traducen en vehículos; el índice coincide con el número de zona.
        vehiculos = []
        for indice in range(self.configuracion.cantidad_vehiculos):
            vehiculos.append(Vehiculo(
                f"V{indice + 1}",
                indice,
                COLORES[indice],
            ))

        # Cada domicilio se agrega una sola vez a la zona indicada por su color final.
        for domicilio in domicilios:
            zona = asignacion[domicilio.identificador]
            vehiculos[zona].domicilios.append(domicilio)

        # Vecino más cercano define el orden; Dijkstra repetido define el recorrido físico.
        for vehiculo in vehiculos:
            vehiculo.ruta_nodos, vehiculo.distancia_metros = construir_ruta(
                depositado.nodo,
                vehiculo.domicilios,
                grafo,
            )
            orden_domicilios, _ = vecino_mas_cercano(
                depositado.nodo,
                vehiculo.domicilios,
                grafo,
            )
            vehiculo.secuencia_domicilios = [
                domicilio.identificador for domicilio in orden_domicilios
            ]

        # Comparación básica: los domicilios se reparten por índice, sin proximidad ni balanceo.
        asignacion_basica = {}
        for indice, domicilio in enumerate(domicilios):
            asignacion_basica[domicilio.identificador] = indice % self.configuracion.cantidad_vehiculos

        # Las rutas básicas se calculan con el mismo planificador para hacer comparables las distancias.
        distancia_basica = {}
        for zona in range(self.configuracion.cantidad_vehiculos):
            domicilios_zona = [
                domicilio for domicilio in domicilios
                if asignacion_basica[domicilio.identificador] == zona
            ]
            _, distancia = construir_ruta(depositado.nodo, domicilios_zona, grafo)
            distancia_basica[zona] = distancia

        return {
            "depositado": depositado,
            "domicilios": domicilios,
            "vehiculos": vehiculos,
            "asignacion_balanceada": asignacion,
            "asignacion_basica": asignacion_basica,
            "distancia_basica": distancia_basica,
            "grafo_conflictos": grafo_conflictos,
        }
