import numpy as np
import matplotlib.pyplot as plt

def plotting_imgE(pts_eyes, name):
    print("si llega")
    plt.style.use("ggplot")
    plt.figure()  # Crear una nueva figura
    plt.plot(list(pts_eyes), label="Eyes Aspect Ratio")
    plt.ylim(0.1, 0.35)
    plt.xlim(0, len(pts_eyes))  # Ajustar el limite del eje X
    plt.ylabel("Eyes Aspect Ratio")
    plt.xlabel("Frame2")
    plt.legend()
    plt.savefig(f'doc/img/eyes/{name}.png')  # Guarda la imagen en formato PNG
    np.savetxt(f"doc/tx/eyes/{name}.csv", pts_eyes, delimiter=";", fmt='%s')