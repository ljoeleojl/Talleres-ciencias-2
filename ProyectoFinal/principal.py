"""Punto de entrada y menú principal del sistema de logística."""

from configuracion.configuracion import Configuracion
from servicios.gestor_datos import GestorDatos
from servicios.gestor_logistica import GestorLogistica
from servicios.gestor_representaciones import GestorRepresentaciones
from visualizacion.mapa import GeneradorMapa
from visualizacion.reportes import GeneradorReportes
import os
import webbrowser
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler


SERVIDOR_MAPA = None


def iniciar_servidor_mapa(carpeta_raiz):
    """Inicia una vez el servidor HTTP usado para mostrar el mapa generado.

    Mantiene el servidor activo mientras el programa principal sigue esperando
    opciones del menú. La variable global evita crear otro servidor si el usuario
    selecciona varias veces la opción de abrir el mapa.

    Entrada:
        carpeta_raiz: directorio que contiene el HTML y otros resultados.

    Salida:
        Instancia activa de ThreadingHTTPServer asociada al puerto local 8765.
    """
    global SERVIDOR_MAPA
    if SERVIDOR_MAPA is not None:
        return SERVIDOR_MAPA

    clase_handler = crear_handler_mapa(carpeta_raiz)
    servidor = ThreadingHTTPServer(("127.0.0.1", 8765), clase_handler)
    SERVIDOR_MAPA = servidor
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    return servidor


def crear_handler_mapa(carpeta_raiz):
    """Crea el manejador HTTP que sirve los archivos del proyecto.

    El manejador utiliza ``directory`` para impedir rutas absolutas codificadas:
    únicamente puede acceder a archivos dentro de la carpeta raíz entregada.
    """
    class HandlerMapa(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=carpeta_raiz, **kwargs)

    return HandlerMapa


def mostrar_representacion(gestor, grafo):
    """Presenta el submenú de las cuatro representaciones clásicas.

    Recibe el grafo condensado de rutas, con un vértice por domicilio y aristas
    dirigidas entre entregas consecutivas de cada vehículo.
    """
    print("\nRepresentaciones del grafo")
    print("1. Matriz de adyacencia")
    print("2. Lista de adyacencia")
    print("3. Matriz de incidencia")
    print("4. Lista de incidencia")
    print("5. Volver")
    opcion = input("Seleccione una opción: ").strip()
    consultas = {
        "1": "adyacencia_matriz",
        "2": "adyacencia_lista",
        "3": "incidencia_matriz",
        "4": "incidencia_lista",
    }
    if opcion in consultas:
        texto = gestor.consultar(consultas[opcion], grafo, limite=None)
        print(texto)


def principal():
    """Coordina la ejecución completa y administra el menú interactivo.

    Responsabilidades:
        1. Crear rutas relativas a datos y resultados.
        2. Cargar o descargar la red vial real.
        3. Resolver coloreado, balanceo y rutas.
        4. Generar mapa y métricas persistentes.
        5. Presentar consultas y abrir el mapa desde el navegador.

    La función termina de forma controlada si el grafo no existe ni puede
    descargarse. No crea calles, distancias ni domicilios ficticios para
    sustituir datos geográficos inexistentes.
    """
    configuracion = Configuracion()
    # Las rutas relativas permiten mover la carpeta del proyecto sin actualizar el código.
    os.makedirs(configuracion.carpeta_datos, exist_ok=True)
    os.makedirs(configuracion.carpeta_resultados, exist_ok=True)

    gestor_datos = GestorDatos(configuracion)
    try:
        grafo, depositado = gestor_datos.cargar_o_descargar()
    except Exception as error:
        print("No fue posible preparar los datos geográficos:")
        print(str(error))
        print("Ejecute el proyecto con conexión a Internet o coloque un GraphML válido en datos/red_vial.graphml.")
        return

    gestor_logistica = GestorLogistica(configuracion)
    resultado = gestor_logistica.resolver(grafo, depositado)

    reportes = GeneradorReportes(configuracion)
    reportes.generar_resumen(resultados=resultado)
    mapa = GeneradorMapa(configuracion)
    mapa.generar_mapa(grafo, depositado, resultado)

    # Las representaciones muestran domicilios y las conexiones de sus rutas finales.
    gestor_representaciones = GestorRepresentaciones(
        grafo,
        resultado["domicilios"],
        resultado["vehiculos"],
    )
    while True:
        print("\nSistema de logística de última milla")
        print("1. Ver métricas")
        print("2. Consultar representaciones del grafo")
        print("3. Consultar representaciones de una zona")
        print("4. Abrir mapa generado")
        print("5. Salir")
        opcion = input("Seleccione una opción: ").strip()
        if opcion == "1":
            reportes.mostrar_tabla_terminal(resultado)
        elif opcion == "2":
            mostrar_representacion(
                gestor_representaciones,
                gestor_representaciones.grafo_rutas,
            )
        elif opcion == "3":
            gestor_representaciones.consultar_zona(
                resultado["domicilios"],
                resultado["asignacion_balanceada"],
            )
        elif opcion == "4":
            ruta = os.path.join(configuracion.carpeta_resultados, "mapa_logistica.html")
            ruta_absoluta = os.path.abspath(ruta)
            print("Mapa:", ruta_absoluta)
            if os.path.exists(ruta_absoluta):
                iniciar_servidor_mapa(configuracion.carpeta_raiz)
                url_mapa = "http://127.0.0.1:8765/resultados/mapa_logistica.html"
                print("Abriendo:", url_mapa)
                webbrowser.open(url_mapa)
            else:
                print("No existe el archivo del mapa.")
        elif opcion == "5":
            break


if __name__ == "__main__":
    principal()
