import numpy as np
import matplotlib.pyplot as plt


def plotting_imgM(pts_mouth, name):
    print("si llega")
    plt.style.use("ggplot")
    plt.figure()  # Crear una nueva figura
    plt.plot(list(pts_mouth), label="Mouth Aspect Ratio")
    plt.ylim(0.1, 0.9)
    plt.xlim(0, len(pts_mouth))  # Ajustar el limite del eje X
    plt.ylabel("Mouth Aspect Ratio")
    plt.xlabel("Frame")
    plt.legend()
    plt.savefig(f'doc/img/mouth/{name}.png')  # Guarda la imagen en formato PNG
    np.savetxt(f"doc/tx/mouth/{name}.csv", pts_mouth, delimiter=";", fmt='%s')