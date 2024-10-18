import numpy as np
# imports de alertas
from home.alerts.lvl1 import alert_lvl_one
from home.alerts.lvl2 import alert_lvl_two
from home.alerts.lvl3 import alert_lvl_three
from home.alerts.lvl4 import alert_lvl_four
# CLASE DESTINADA A REALIZAR CALCULOS NECESARIOS

# funcion para calcular punto intermedio de ojos y boca
def aspect_ratio(coordinates):
    # estas coordenadas son los de la formula solo que con arrays
    d_A = np.linalg.norm(np.array(coordinates[1]) - np.array(coordinates[5]))
    d_B = np.linalg.norm(np.array(coordinates[2]) - np.array(coordinates[4]))
    d_C = np.linalg.norm(np.array(coordinates[0]) - np.array(coordinates[3]))

    return (d_A + d_B) / (2 * d_C)

# funcion para calcular promedio de dos puntos
def average(x, y):
    return (x + y) / 2

# funcion para calular la distancia
def calculate_distance(point1, point2):
    return np.sqrt((point2[0] - point1[0])**2 + (point2[1]- point1[1])**2)

# funcion para calcular el centro de la mano
def palm_centroid(cordinates_list):
    coordinates = np.array(cordinates_list)
    centroid = np.mean(cordinates_list, axis=0)
    centroid = int(centroid[0]), int(centroid[1])
    return centroid

# funcion que decide que alerta se activa
def activate_alert (level):
    alert_active = True
    print("activando alerta nivel: ", level)
    if level == 1:
        alert_lvl_one(True)
    elif level == 2:
        alert_lvl_two(True)
    elif level == 3:
        alert_lvl_three(True)
    elif level == 4:
        alert_lvl_four(True)
