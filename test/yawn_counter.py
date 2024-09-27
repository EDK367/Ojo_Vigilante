# aca se ara la prueba individual de contenos de los ojos
import cv2
import mediapipe as mp
import numpy as np
import matplotlib.pyplot as plt
from collections import deque

name = input("Ingrese su nombre: ")
def mouth_aspect_ratio(coordinates):
    # estas coordenadas son los de la formula solo que con arrays
    d_A = np.linalg.norm(np.array(coordinates[1]) - np.array(coordinates[5]))
    d_B = np.linalg.norm(np.array(coordinates[2]) - np.array(coordinates[4]))
    d_C = np.linalg.norm(np.array(coordinates[0]) - np.array(coordinates[3]))

    return (d_A + d_B) / (2 * d_C)

def plotting_mouth(pts_mouth, line1):
    global figure
    pts = np.linspace(0, 20, 64)
    if line1 == []:
        plt.style.use("ggplot")
        plt.ion()

        figure, ax = plt.subplots()
        line1, = ax.plot(pts, pts_mouth)
        plt.ylim(0.1, 0.9)
        plt.xlim(0.1, 20) # aca esta el eje x
        plt.ylabel("Mouth", fontsize=5)
    else:
        line1.set_ydata(pts_mouth)
        figure.canvas.draw()
        figure.canvas.flush_events()
    
    return line1
def plotting_img():
    plt.style.use("ggplot")
    plt.figure()  # Crear una nueva figura
    plt.plot(list(pts_mouth), label="Mouth Aspect Ratio")
    plt.ylim(0.1, 0.9)
    plt.xlim(0, len(pts_mouth))  # Ajustar el límite del eje X
    plt.ylabel("Mouth Aspect Ratio")
    plt.xlabel("Frame")
    plt.legend()
    plt.savefig(f'doc/img/mouth/{name}.png')  # Guarda la imagen en formato PNG

mp_face_mesh = mp.solutions.face_mesh
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

index_mouth = [61, 37, 267, 291, 314, 84]
YAWN_ACTIVETE = 0.50
NUM_FRAME = 20
aux_counter = 0
yawn_counter = 0
line1 = [] 
pts_mouth = deque(maxlen=64)
i = 0

try:
    with mp_face_mesh.FaceMesh(
        static_image_mode=False, 
        max_num_faces=1,
        min_detection_confidence=0.8,
        min_tracking_confidence=0.9 
        ) as face_mesh:

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.flip(frame, 1)
            height, width, _ = frame.shape 
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(frame_rgb)

            cordinate_yawn = []

            if results.multi_face_landmarks is not None:
                for face_landmarks in results.multi_face_landmarks:
                    for index in index_mouth:
                        x = int(face_landmarks.landmark[index].x * width)
                        y = int(face_landmarks.landmark[index].y * height)
                        cordinate_yawn.append([x,y])
                        cv2.circle(frame, (x, y), 2, (255, 0, 255), 1)
                total_yawn = mouth_aspect_ratio(cordinate_yawn)

                print(total_yawn)

                if total_yawn > YAWN_ACTIVETE:
                        aux_counter += 1
                        #print("aca esta el conteo ", aux_counter)
                else:
                    if aux_counter >= NUM_FRAME:
                        aux_counter = 0
                        yawn_counter += 1
                #print("total yawn ", yawn_counter)


                # aca logica de la grafica
                pts_mouth.append(total_yawn) #almacenar los datos
                if i > 64: # se verifican los 64 datos
                    line1 = plotting_mouth(pts_mouth, line1)
                i += 1
            cv2.imshow("Mouth", frame) 

            k = cv2.waitKey(1) & 0xFF
            if k == 102:  
                break
            key = cv2.waitKey(20)
            if key == 27 or not cv2.getWindowProperty("Mouth", cv2.WND_PROP_VISIBLE):     
                break
           

finally:
    cap.release()
    cv2.destroyAllWindows()
     # Graficar y guardar la imagen final después de que el bucle ha terminado
    plotting_img()
    plt.close('all')
