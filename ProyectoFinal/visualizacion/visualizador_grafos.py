"""Herramientas para generar una imagen estática de la red y una ruta."""

import networkx as nx
import matplotlib.pyplot as plt


def visualizar_red(grafo, ruta_nodos=None, archivo="resultados/red_y_ruta.png"):
    pos = {nodo: (datos["x"], datos["y"]) for nodo, datos in grafo.nodes(data=True)}
    figura, eje = plt.subplots(figsize=(10, 8))
    nx.draw(grafo, pos=pos, node_size=8, edge_color="#bbbbbb", ax=eje)
    if ruta_nodos:
        pares = list(zip(ruta_nodos[:-1], ruta_nodos[1:]))
        nx.draw_networkx_edges(grafo, pos, edgelist=pares, edge_color="#d62728", width=2, ax=eje)
    plt.tight_layout()
    plt.savefig(archivo, dpi=150)
    plt.close(figura)
