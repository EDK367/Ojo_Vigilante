import numpy as np
import cv2
import matplotlib.pyplot as plt

# ESTA CLASE SERVIRA PARA PURO DIBUJO
# funciones para dibujar el triangulo de los cabeceos
def drawing_line(point1, point2, frame, color=(255, 255, 255)):
    cv2.line(frame, point1, point2, color, thickness=2)
    
def drawing_triangle(frame, point1, point2, point3, point_center):
    drawing_line(point1, point2, frame)
    drawing_line(point2, point3, frame)
    drawing_line(point3, point1, frame)
    drawing_line(point1, point_center, frame)

# funcion para plotear la grafica de la boca
def plotting_imgMouth(pts_mouth, name):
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

# funcion para plotear la grafica de los ojos
def plotting_imgEyes(pts_eyes, name):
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