"""Calcula, presenta y guarda las métricas y la comparación logística."""

import csv
import os


class GeneradorReportes:
    def __init__(self, configuracion):
        self.configuracion = configuracion

    def generar_resumen(self, resultados):
        """Calcula métricas, guarda CSV/TXT y agrega la ruta de domicilio a CSV."""
        vehiculos = resultados["vehiculos"]
        total_domicilios = len(resultados["domicilios"])
        rutas = []
        for vehiculo in vehiculos:
            entregas = len(vehiculo.domicilios)
            carga = (entregas / total_domicilios * 100.0) if total_domicilios else 0.0
            tiempo_horas = vehiculo.distancia_metros / 1000.0 / self.configuracion.velocidad_promedio_kmh
            rutas.append({
                "Vehículo": vehiculo.identificador,
                "Zona": vehiculo.zona,
                "Entregas": entregas,
                "Distancia total km": round(vehiculo.distancia_metros / 1000.0, 3),
                "Tiempo estimado min": round(tiempo_horas * 60.0, 1),
                "Carga trabajo": round(carga, 2),
            })

        ruta_csv = os.path.join(self.configuracion.carpeta_resultados, "metricas.csv")
        with open(ruta_csv, "w", newline="", encoding="utf-8") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=rutas[0].keys())
            escritor.writeheader()
            escritor.writerows(rutas)

        ruta_rutas = os.path.join(self.configuracion.carpeta_resultados, "rutas.csv")
        nombres_deposito = resultados["depositado"].nombre
        with open(ruta_rutas, "w", newline="", encoding="utf-8") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(["Vehículo", "Zona", "Secuencia de entrega", "Distancia km"])
            for vehiculo in vehiculos:
                secuencia = getattr(vehiculo, "secuencia_domicilios", [])
                recorrido = " -> ".join([nombres_deposito] + secuencia + [nombres_deposito])
                escritor.writerow([
                    vehiculo.identificador,
                    vehiculo.zona,
                    recorrido,
                    round(vehiculo.distancia_metros / 1000.0, 3),
                ])

        cargas = [fila["Entregas"] for fila in rutas]
        distancias = [vehiculo.distancia_metros for vehiculo in vehiculos]
        resumen = {
            "total_domicilios": total_domicilios,
            "cantidad_vehiculos": len(vehiculos),
            "cantidad_zonas": len(set(resultados["asignacion_balanceada"].values())),
            "distancia_total_km": sum(distancias) / 1000.0,
            "distancia_promedio_km": (sum(distancias) / len(distancias) / 1000.0) if distancias else 0.0,
            "vehiculo_mayor_carga": rutas[cargas.index(max(cargas))]["Vehículo"],
            "vehiculo_menor_carga": rutas[cargas.index(min(cargas))]["Vehículo"],
            "diferencia_carga": max(cargas) - min(cargas),
            "distancia_basica_km": sum(resultados["distancia_basica"].values()) / 1000.0,
        }
        ruta_txt = os.path.join(self.configuracion.carpeta_resultados, "resumen.txt")
        with open(ruta_txt, "w", encoding="utf-8") as archivo:
            for clave, valor in resumen.items():
                archivo.write(f"{clave}: {valor}\n")

        ruta_comparacion = os.path.join(self.configuracion.carpeta_resultados, "comparacion.csv")
        conteo_basico = {}
        conteo_balanceado = {}
        for zona in range(self.configuracion.cantidad_vehiculos):
            conteo_basico[zona] = sum(
                1 for valor in resultados["asignacion_basica"].values() if valor == zona
            )
            conteo_balanceado[zona] = sum(
                1 for valor in resultados["asignacion_balanceada"].values() if valor == zona
            )
        with open(ruta_comparacion, "w", newline="", encoding="utf-8") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow([
                "Zona",
                "Entregas basicas",
                "Entregas balanceadas",
                "Diferencia carga basica",
                "Diferencia carga balanceada",
                "Distancia basica km",
                "Distancia balanceada km",
            ])
            for zona in range(self.configuracion.cantidad_vehiculos):
                diferencia_basica = max(conteo_basico.values()) - min(conteo_basico.values())
                diferencia_balanceada = max(conteo_balanceado.values()) - min(conteo_balanceado.values())
                vehiculo = vehiculos[zona]
                escritor.writerow([
                    zona,
                    conteo_basico[zona],
                    conteo_balanceado[zona],
                    diferencia_basica,
                    diferencia_balanceada,
                    round(resultados["distancia_basica"][zona] / 1000.0, 3),
                    round(vehiculo.distancia_metros / 1000.0, 3),
                ])
        return resumen

    def mostrar_tabla_terminal(self, resultados):
        vehiculos = resultados["vehiculos"]
        total = len(resultados["domicilios"])
        print("Vehículo | Zona | Entregas | Distancia km | Tiempo min | Carga")
        for vehiculo in vehiculos:
            carga = len(vehiculo.domicilios) / total * 100 if total else 0
            tiempo = vehiculo.distancia_metros / 1000 / self.configuracion.velocidad_promedio_kmh * 60
            print(
                f"{vehiculo.identificador} | {vehiculo.zona} | {len(vehiculo.domicilios)} | "
                f"{vehiculo.distancia_metros / 1000:.3f} | {tiempo:.1f} | {carga:.1f}%"
            )
