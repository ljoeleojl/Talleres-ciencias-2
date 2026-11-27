# Proyecto 3 - Segmentación y logística de última milla en Bogotá

Aplicación universitaria desarrollada en Python para resolver una operación de reparto
en una porción urbana de Teusaquillo. El programa descarga o reutiliza una red vial real
de OpenStreetMap, crea domicilios simulados sobre vías existentes, divide las entregas,
asigna cuatro vehículos y calcula recorridos que comienzan y terminan en el depósito.

## 1. Escenario seleccionado

- **Barrio:** Teusaquillo, Bogotá.
- **Localidad:** Teusaquillo.
- **Zona:** sector inmediato a la Carrera 15.
- **Depósito real:** Éxito Carrera 15.
- **Coordenadas del depósito:** `4.6389439, -74.0677174`.
- **Polígono de trabajo:** norte `4.6422`, sur `4.6357`, oeste `-74.0712`, este `-74.0639`.
- **Área aproximada:** `0.7 km²`.
- **Vehículos utilizados:** 4.
- **Domicilios utilizados:** 40.
- **Velocidad estimada configurable:** `22 km/h`.

Los 40 domicilios son simulados. Se generan de manera determinista sobre nodos reales
de la red vial y se identifican como tales en `datos/domicilios.json`. No representan
direcciones reales verificadas.

## 2. Cómo funciona el programa

El flujo principal comienza en `principal.py`:

1. Crea las carpetas de datos y resultados.
2. Carga `datos/red_vial.graphml` si existe. En caso contrario, descarga la red vial con
   OSMnx, la valida y la guarda localmente.
3. Crea el depósito Éxito Carrera 15 y lo asocia al nodo vial más cercano.
4. Carga o genera 40 domicilios sobre nodos reales dentro del polígono.
5. Construye un grafo de conflictos. Dos domicilios son conflictivos si están separados
   por menos de 220 metros.
6. Aplica coloreado greedy para asignar cuatro zonas.
7. Balancea las zonas hasta obtener diez domicilios por vehículo.
8. Ejecuta Dijkstra explícito para calcular caminos mínimos con la longitud real de las vías.
9. Ordena las entregas de cada vehículo mediante heurística del vecino más cercano.
10. Une los caminos mínimos entre cada punto consecutivo y regresa al depósito.
11. Genera métricas, comparación, rutas y el mapa interactivo.
12. Permite consultar las cuatro representaciones del grafo desde el menú.

El recorrido físico no se dibuja como líneas rectas. Cada segmento corresponde a calles
reales, aristas del grafo OSM y geometrías contenidas en el GraphML.

## 3. Dependencias necesarias

Instalar Python `3.11` o superior y ejecutar desde PowerShell:

```powershell
# Desde una terminal ubicada dentro de la carpeta del proyecto
python -m venv .venv
```

Activar el entorno en Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Activar el entorno en Linux o macOS:

```bash
source .venv/bin/activate
```

Instalar dependencias en ambos sistemas:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

La ruta anterior no requiere modificar el código. Todas las rutas internas se construyen
desde la ubicación del proyecto mediante `os.path` y funcionan también al mover la carpeta
a otro equipo o usuario.

Dependencias principales:

| Dependencia | Uso |
|---|---|
| `osmnx` | Descarga, carga y procesamiento de red vial OSM |
| `networkx` | Modelado y manipulación de grafos |
| `pandas` | Tablas y archivos CSV |
| `numpy` | Operaciones numéricas y matrices |
| `matplotlib` | Visualización estática auxiliar |
| `folium` | Mapa interactivo HTML |
| `geopandas` | Operaciones geográficas compatibles con OSMnx |
| `shapely` | Geometría de calles y polígonos |
| `scikit-learn` | Asociación geográfica más cercana usada por OSMnx |

La red local `datos/red_vial.graphml` permite ejecutar el cálculo sin volver a descargar OSM.
Las teselas del mapa se cargan en línea y requieren Internet para mostrar el fondo cartográfico.

## 4. Ejecución

Ejecutar:

```powershell
python principal.py
```

Opciones del menú:

1. Mostrar métricas de vehículos.
2. Consultar matriz de adyacencia, lista de adyacencia, matriz de incidencia o lista de incidencia.
3. Consultar las representaciones de una zona.
4. Abrir el mapa interactivo en el navegador.
5. Terminar la aplicación.

### Qué representan las matrices y las listas

Las cuatro representaciones de consola muestran un **grafo condensado de las rutas finales**:

- **Vértices:** únicamente los domicilios, identificados como `D01` a `D40`.
- **Aristas:** una conexión dirigida entre dos domicilios consecutivos en la ruta final de
  un vehículo. El sentido de la arista indica el orden de visita.
- **Peso:** la distancia en metros del camino mínimo por calles OSM entre esos domicilios,
  calculada con Dijkstra. La lista también indica el vehículo y los nombres de las calles
  disponibles en OSM para ese tramo.
- **Identificadores de arista:** `A001`, `A002`, etc. En la matriz de incidencia se muestra
  además el vehículo y la dirección, por ejemplo `A001 V1:D01>D02`.

Por eso, una arista entre domicilios resume varias calles e intersecciones del grafo vial
real; no es una línea recta ni una calle inventada. Las intersecciones de OSM siguen
utilizándose internamente para encontrar los caminos, pero no aparecen como vértices en
estas representaciones. El depósito tampoco aparece porque estas matrices y listas tienen
como vértices exclusivamente los domicilios.

Para que las matrices no se corten horizontalmente en la consola, se imprimen por bloques
de columnas: ocho domicilios por bloque para adyacencia y cinco conexiones por bloque para
incidencia. Cada bloque conserva todas las filas, así que se pueden consultar los 40 domicilios.

La opción de representaciones generales muestra los 40 domicilios y las conexiones de
todas las rutas; la opción por zona muestra solo los domicilios y conexiones de ese vehículo.
El grafo de conflictos es distinto: conecta domicilios cercanos para el coloreado y el
balanceo, y no representa recorridos.

## 5. Arquitectura

- `principal.py`: inicialización y menú.
- `configuracion/`: parámetros geográficos y operativos.
- `modelos/`: depósito, domicilio, vehículo, zona y grafo.
- `algoritmos/`: Dijkstra, coloreado greedy, balanceo y heurística TSP.
- `representaciones/`: matriz y lista de adyacencia e incidencia.
- `servicios/`: carga de datos, logística y consultas.
- `visualizacion/`: mapa Folium y archivos de resultados.
- `pruebas/`: pruebas locales sin necesidad de descargar la red.
- `datos/`: GraphML real, domicilios y documentación.
- `resultados/`: mapa, tablas y resumen generado.

## 6. Algoritmos implementados

El programa aplica los tres algoritmos centrales requeridos para resolver el problema:

1. **Dijkstra** calcula las distancias mínimas y los caminos reales sobre la red vial.
2. **Coloreado greedy** divide los domicilios en zonas sin asignar domicilios cercanos al mismo color.
3. **Balanceo y ruta por zona** distribuye equitativamente las entregas y usa vecino más cercano
   con Dijkstra repetido para planificar una ruta independiente por vehículo.

### Dijkstra

El algoritmo está implementado explícitamente con una cola de prioridad. Utiliza el atributo
`length` de las aristas y reconstruye el camino mediante los nodos predecesores.

Se usa para calcular:

- El camino mínimo entre el depósito y cada domicilio.
- Los caminos mínimos entre domicilios de una misma zona.
- Cada segmento consecutivo de las rutas.
- La distancia que se añade al regresar al depósito.

Como el peso de cada arista es la longitud real en metros, la distancia obtenida no utiliza
líneas rectas ni cruza edificios y parques sin vías.

### Coloreado greedy

Se crea un grafo cuyos nodos son los domicilios. Una arista representa proximidad inferior
o igual a 220 metros. El algoritmo prueba colores crecientes y selecciona el menor disponible
que no esté ocupado por un domicilio conflictivo.

Esto representa la partición solicitada por el problema: cada color identifica una zona
de reparto y dos domicilios cercanos no pueden compartir el mismo color. El vértice se
procesa una sola vez, asignando el primer color disponible que no haya sido usado por sus
vecinos conflictivos.

### Balanceo

Después del coloreado se controla la carga por zona. Los domicilios pueden cambiar de zona
si la zona destino tiene menor carga y no contiene vecinos conflictivos. Esto produce diez
domicilios por vehículo.

El balanceo complementa al coloreado convencional porque el coloreado greedy por sí solo
podría concentrar demasiados domicilios en pocos colores. Primero se conserva la restricción
de conflicto y después se iguala la cantidad de domicilios por zona.

### Planificación de rutas

Para cada zona se aplica vecino más cercano desde el depósito. Después, los pares de
domicilios consecutivos se unen con caminos mínimos calculados por Dijkstra. Finalmente,
el último punto se conecta al depósito.

La heurística TSP simple selecciona en cada paso el domicilio no visitado más cercano a
la ubicación actual. Aunque no garantiza el recorrido global óptimo, reduce de forma
práctica la longitud recorrida y permite resolver rápidamente los 40 domicilios. La ruta
final es independiente para cada vehículo y siempre incluye el regreso al depósito.

## 7. Resultados obtenidos

Los resultados siguientes corresponden a la última ejecución con el GraphML local.

**Verificación del cumplimiento:** la red real contiene 530 nodos y 1265 aristas con pesos
positivos. El cálculo usa Dijkstra explícito y un grafo de conflictos resuelto mediante
coloreado greedy; el balanceo produjo cuatro zonas de reparto y la ruta de cada vehículo
se construyó con vecino más cercano y Dijkstra repetido. Todas las rutas comienzan y
terminan en el depósito. El resultado incluye el mapa con zonas y recorridos, la tabla de
carga y distancia y la comparación entre la asignación básica y la asignación balanceada.

| Vehículo | Zona | Entregas | Distancia total | Tiempo estimado | Carga |
|---|---:|---:|---:|---:|---:|
| V1 | 0 | 10 | 4.018 km | 11.0 min | 25 % |
| V2 | 1 | 10 | 3.602 km | 9.8 min | 25 % |
| V3 | 2 | 10 | 3.573 km | 9.7 min | 25 % |
| V4 | 3 | 10 | 3.771 km | 10.3 min | 25 % |

Resumen:

- Total de domicilios: 40.
- Vehículos utilizados: 4.
- Zonas generadas: 4.
- Distancia total de la flota: 14.963 km.
- Distancia promedio por vehículo: 3.741 km.
- Vehículo con mayor carga: V1.
- Vehículo con menor carga: V1, empatado con los demás.
- Diferencia de carga: 0 domicilios.

La comparación básica y la asignación balanceada dejan ambos diez domicilios por zona.
La asignación balanceada modificó ligeramente las distancias individuales:

| Zona | Asignación básica | Asignación balanceada |
|---|---:|---:|
| 0 | 3.962 km | 4.018 km |
| 1 | 3.665 km | 3.602 km |
| 2 | 3.619 km | 3.573 km |
| 3 | 3.711 km | 3.771 km |

La distancia básica de toda la flota fue 14.958 km y la balanceada 14.963 km. Por tanto,
el balanceo igualó la carga sin aumentar significativamente la distancia total.

### Comparación con la asignación básica

La asignación básica reparte los domicilios de forma consecutiva entre los vehículos:
el domicilio `D01` va a una zona, el siguiente a la siguiente zona y así sucesivamente.
No considera proximidad geográfica ni vecindarios conflictivos.

La asignación final usa coloreado greedy y balanceo de carga:

- Cuenta primero los domicilios cercanos que forman conflictos.
- Asigna colores evitando que vecinos conflictivos compartan zona.
- Redistribuye solamente hacia zonas con menor carga.
- Calcula nuevamente las rutas y distancias finales.

La comparación mide para cada zona la cantidad de domicilios, la diferencia máxima de carga,
la distancia básica y la distancia balanceada. El resultado real muestra cargas iguales de
10 domicilios por vehículo y una variación pequeña en las distancias. Esto demuestra que
la segmentación mejora el equilibrio del trabajo sin garantizar por sí sola una distancia
menor en todos los vehículos.

## 8. Ruta que sigue cada vehículo

En todas las rutas se comienza en el depósito, se recorren los domicilios indicados y se
regresa al Éxito Carrera 15:

- **V1 / Zona 0:** Éxito Carrera 15 → D25 → D37 → D01 → D05 → D17 → D09 → D33 → D13 → D29 → D20 → Éxito Carrera 15.
- **V2 / Zona 1:** Éxito Carrera 15 → D38 → D02 → D10 → D06 → D30 → D26 → D34 → D23 → D14 → D18 → Éxito Carrera 15.
- **V3 / Zona 2:** Éxito Carrera 15 → D39 → D03 → D11 → D07 → D31 → D27 → D24 → D19 → D15 → D35 → Éxito Carrera 15.
- **V4 / Zona 3:** Éxito Carrera 15 → D40 → D22 → D04 → D08 → D12 → D28 → D21 → D16 → D36 → D32 → Éxito Carrera 15.

Estas secuencias son el orden de entrega. El recorrido físico está compuesto por los caminos
mínimos completos que conectan esos domicilios sobre las vías reales.

## 9. Archivos generados

- `resultados/mapa_logistica.html`: mapa interactivo.
- `resultados/metricas.csv`: métricas por vehículo.
- `resultados/rutas.csv`: secuencia de domicilios de cada vehículo.
- `resultados/comparacion.csv`: comparación básica contra balanceada.
- `resultados/resumen.txt`: resumen cuantitativo.
- `datos/red_vial.graphml`: red vial real reutilizable.
- `datos/domicilios.json`: domicilios simulados asociados a nodos reales.

## 10. Pruebas

Las pruebas no requieren Internet ni descargar OSM:

```powershell
python -m unittest discover -s pruebas -p "prueba_*.py" -v
```

Cubren Dijkstra, reconstrucción de caminos, coloreado, restricciones de conflictos,
balanceo, representaciones, identificadores legibles y continuidad de rutas.
