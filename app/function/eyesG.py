# importaciones necesarias
import numpy as np
import matplotlib.pyplot as plt
from collections import deque

# funcion para dibujar la grafica en tiempo real de los ojos
def plotting_eyes(pts_eyes, line2):
    global figure
    pts = np.linspace(0, 10, 64)
    if line2 == []:
        plt.style.use("ggplot")
        plt.ion()

        figure, ax = plt.subplots()
        line2, = ax.plot(pts, pts_eyes)
        plt.ylim(0.1, 0.35)
        plt.xlim(0.1, 10) 
        plt.ylabel("EYES", fontsize=10)
    else:
        line2.set_ydata(pts_eyes)
        figure.canvas.draw()
        figure.canvas.flush_events()
    return line2