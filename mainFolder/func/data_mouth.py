import numpy as np
import matplotlib.pyplot as plt
from collections import deque

def plotting_imgM(pts_mouth, name):
    plt.style.use("ggplot")
    plt.figure()  # Crear una nueva figura
    plt.plot(list(pts_mouth), label="Mouth Aspect Ratio")
    plt.ylim(0.1, 0.9)
    plt.xlim(0, len(pts_mouth))  # Ajustar el limite del eje X
    plt.ylabel("Mouth Aspect Ratio")
    plt.xlabel("Frame")
    plt.legend()
    plt.savefig(f'doc/img/mouth/{name}.png')  # Guarda la imagen en formato PNG