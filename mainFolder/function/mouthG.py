# importaciones necesarias
import numpy as np
import matplotlib.pyplot as plt
from collections import deque

# funcion para dibujar la grafica en tiempo real de la boca
def plotting_mouth(pts_mouth, line1):
    global figure
    pts = np.linspace(0, 20, 64)
    if line1 == []:
        plt.style.use("ggplot")
        plt.ion()

        figure, ax = plt.subplots()
        line1, = ax.plot(pts, pts_mouth)
        plt.ylim(0.1, 0.9)
        plt.xlim(0.1, 20) 
        plt.ylabel("Mouth", fontsize=10)
    else:
        line1.set_ydata(pts_mouth)
        figure.canvas.draw()
        figure.canvas.flush_events()
    return line1

