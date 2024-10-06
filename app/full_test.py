# importamos las librerias necesarias
import cv2
import mediapipe as mp
import numpy as np
import matplotlib.pyplot as plt
from collections import deque
from function.mouth_points import mouth_aspect_ratio
from function.eyes_point import eye_aspect_ratio
from function.mouthG import plotting_mouth
from function.eyesG import plotting_eyes
from func.data_mouth import plotting_imgM
from func.data_eyes import plotting_imgE


name = input("Ingrese su nombre: ")

# Declaracion de variables para el dibujo de puntos faciales y mallas
mp_face_mesh = mp.solutions.face_mesh
mp_drawing = mp.solutions.drawing_utils
mp_holistic = mp.solutions.holistic

# Puntos para definir los ojos y la boca
index_left_eye = [33, 160, 158, 133, 153, 144]
index_right_eye = [362, 385, 387, 263, 373, 380]
index_mouth = [61, 37, 267, 291, 314, 84]

# Configuracion de la camara
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# Variables de control para conteos y seguimiento
YAWN_ACTIVETE = 0.60
NUM_FRAME1 = 30
aux_counter1 = 0

CLOSED_EYE = 0.20
NUM_FRAME2 = 5
aux_counter2 = 0

# Conteos para detecciones
longBlinks = 0
shortBlinks = 0
yawns = 0
cabeceo = 0
rubs = 0

# Almacenamiento de puntos para graficos de boca y ojos
line1 = [] # boca
line2 = [] # ojos
pts_mouth = deque(maxlen=64)
pts_mouthImg = []
pts_eyes = deque(maxlen=64)
pts_eyesImg = []
iM = 0
iE = 0

# Creando la ventana para mostrar
cv2.namedWindow('Ojo Vigilante', cv2.WINDOW_NORMAL)

try:
    # Configuracion de Mediapipe Holistic
    with mp_holistic.Holistic(
        static_image_mode=False,
        model_complexity=0,

        min_detection_confidence=0.8,
        min_tracking_confidence=0.9
    ) as holistic:
        
        # Bucle principal para la captura de video
        while True:
            ret, frame = cap.read()
            if ret == False:
                break
            frame = cv2.flip(frame, 1)  # Modo espejo

            # Obtener las dimensiones de la ventana
            try:
                screenWidth = cv2.getWindowImageRect('Ojo Vigilante')[2]
                screenHeight = cv2.getWindowImageRect('Ojo Vigilante')[3]
            except cv2.error:
                screenWidth, screenHeight = frame.shape[1], frame.shape[0]

            frame = cv2.resize(frame, (screenWidth, screenHeight))
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Procesamos la imagen con Mediapipe Holistic
            results = holistic.process(frame_rgb)

            # Deteccion de malla facial (cara y boca)
            if results.face_landmarks:
                mp_drawing.draw_landmarks(
                    frame, results.face_landmarks, mp_holistic.FACEMESH_CONTOURS,
                    mp_drawing.DrawingSpec(color=(255, 255, 0), thickness=1, circle_radius=1),
                    mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=1)
                )

                # Detectamos la boca
                cordinate_yawn = []
                for index in index_mouth:
                    x = int(results.face_landmarks.landmark[index].x * screenWidth)
                    y = int(results.face_landmarks.landmark[index].y * screenHeight)
                    cordinate_yawn.append([x, y])
                    cv2.circle(frame, (x, y), 2, (255, 0, 255), 1)
                total_yawn = mouth_aspect_ratio(cordinate_yawn)
                pts_mouth.append(total_yawn)
                pts_mouthImg.append(total_yawn)

                if total_yawn > YAWN_ACTIVETE:
                    aux_counter1 += 1
                else:
                    if aux_counter1 >= NUM_FRAME1:
                        aux_counter1 = 0
                        yawns += 1

            # Deteccion de ojos (izquierdo y derecho)
            if results.face_landmarks:
                coordinate_left_eye = []
                coordinate_right_eye = []
                for index in index_left_eye:
                    x = int(results.face_landmarks.landmark[index].x * screenWidth)
                    y = int(results.face_landmarks.landmark[index].y * screenHeight)
                    coordinate_left_eye.append([x, y])
                    cv2.circle(frame, (x, y), 2, (100, 100, 100), 1)
                    cv2.circle(frame, (x, y), 1, (128, 0, 250), 1)

                for index in index_right_eye:
                    x = int(results.face_landmarks.landmark[index].x * screenWidth)
                    y = int(results.face_landmarks.landmark[index].y * screenHeight)
                    coordinate_right_eye.append([x, y])
                    cv2.circle(frame, (x, y), 2, (0, 0, 0), 1)
                    cv2.circle(frame, (x, y), 1, (0, 45, 0), 1)

                left_eye = eye_aspect_ratio(coordinate_left_eye)
                right_eye = eye_aspect_ratio(coordinate_right_eye)
                total_eye = (left_eye + right_eye) / 2

                pts_eyes.append(total_eye)
                pts_eyesImg.append(total_eye)

                if total_eye < CLOSED_EYE:
                    aux_counter2 += 1
                else:
                    if aux_counter2 >= NUM_FRAME1:
                        aux_counter2 = 0
                        shortBlinks += 1

            # Dibujo de manos
            if results.left_hand_landmarks:
                mp_drawing.draw_landmarks(
                    frame, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(255, 255, 0), thickness=2, circle_radius=1),
                    mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
                )

            if results.right_hand_landmarks:
                mp_drawing.draw_landmarks(
                    frame, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=1),
                    mp_drawing.DrawingSpec(color=(57, 143, 0), thickness=2)
                )

            # Dibujo de la postura
            if results.pose_landmarks:
                mp_drawing.draw_landmarks(
                    frame, results.pose_landmarks, mp_holistic.POSE_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(203, 192, 255), thickness=2, circle_radius=1),
                    mp_drawing.DrawingSpec(color=(203, 192, 255), thickness=2)
                )

            # Mostrar contadores en pantalla
            cv2.rectangle(frame, (0, int(screenHeight * 0.85)), (int(screenWidth * 0.2), screenHeight), (0, 0, 0), -1)
            cv2.putText(frame, f"Parpadeos Largos: {longBlinks}", (5, screenHeight - 95), cv2.FONT_HERSHEY_COMPLEX_SMALL, 0.85, (255, 255, 0), 0, cv2.LINE_AA)
            cv2.putText(frame, f"Parpadeos Cortos: {shortBlinks}", (5, screenHeight - 75), cv2.FONT_HERSHEY_COMPLEX_SMALL, 0.85, (255, 255, 0), 0, cv2.LINE_AA)
            cv2.putText(frame, f"Bostezos: {yawns}", (5, screenHeight - 55), cv2.FONT_HERSHEY_COMPLEX_SMALL, 0.85, (255, 255, 0), 0, cv2.LINE_AA)
            cv2.putText(frame, f"Cabeceos: {cabeceo}", (5, screenHeight - 35), cv2.FONT_HERSHEY_COMPLEX_SMALL, 0.85, (255, 255, 0), 0, cv2.LINE_AA)
            cv2.putText(frame, f"Frotaciones de ojos: {rubs}", (5, screenHeight - 15), cv2.FONT_HERSHEY_COMPLEX_SMALL, 0.85, (255, 255, 0), 0, cv2.LINE_AA)

            # Mostramos el frame procesado
            cv2.imshow("Ojo Vigilante", frame)

            # Graficar si hay suficientes datos
            if len(pts_mouth) > 64:
                line1 = plotting_mouth(pts_mouth, line1)
            if len(pts_eyes) > 64:
                line2 = plotting_eyes(pts_eyes, line2)

            # Cerrar la aplicacion
            k = cv2.waitKey(1) & 0xFF
            if not cv2.getWindowProperty("Ojo Vigilante", cv2.WND_PROP_VISIBLE):
                plt.close('all')
                break
            if k == ord('f') or k == 27:
                plt.close('all')
                break

finally:
    cap.release()
    cv2.destroyAllWindows()
    plt.close('all')

    # Graficar y guardar los datos de ojos y boca despues de que el bucle haya terminado
    if name:
        plotting_imgM(pts_mouthImg, name)
        plotting_imgE(pts_eyesImg, name)
