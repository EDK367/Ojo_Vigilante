# CLASE DONDE TENDRA TODAS LAS FUNCIONES PARA OBTENER LOS PUNTOS MEDIOS 
import numpy as np

# funcion para obtener los bostezos 
def mouth_aspect_ratio(coordinates):
    # estas coordenadas son los de la formula solo que con arrays
    d_A = np.linalg.norm(np.array(coordinates[1]) - np.array(coordinates[5]))
    d_B = np.linalg.norm(np.array(coordinates[2]) - np.array(coordinates[4]))
    d_C = np.linalg.norm(np.array(coordinates[0]) - np.array(coordinates[3]))

    return (d_A + d_B) / (2 * d_C)