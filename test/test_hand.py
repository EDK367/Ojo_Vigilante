import cv2
import numpy as np
from math import acos, degrees
import mediapipe as mp

# calcular el centro de la mano 
def palm_centroid(cordinates_list):
    coordinates = np.array(cordinates_list)
    centroid = np.mean(cordinates_list, axis=0)
    centroid = int(centroid[0]), int(centroid[1])
    return centroid

# mediapipe para las manos 
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles
mp_hands = mp.solutions.hands


cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 900)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 600)

# puntos claves de deteccion
thumb_points = [1, 2, 4]
palm_points = [0, 1, 2, 5, 9, 13, 17]
fingertips_points = [8, 12, 16, 20]
finger_base = [6, 10, 14, 18]

# suavizado de conteo
fingers_history = []

with mp_hands.Hands(
    model_complexity=1,
    max_num_hands=2, 
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
) as hands:
    while True:
        ret, frame = cap.read()
        if ret == False:
            break
        frame = cv2.flip(frame, 1)  
        height, width, _ = frame.shape
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(frame_rgb)
        counter = "_"
        counter_smoothed = "_"  

        total_fingers = 0  

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                cordinates_thumb = []
                cordinates_palm = []
                cordinates_ft = []
                cordinates_fb = []
                
                # coordenadas del pulgar
                for index in thumb_points:
                    x = int(hand_landmarks.landmark[index].x * width)
                    y = int(hand_landmarks.landmark[index].y * height)
                    cordinates_thumb.append([x, y])
                
                # coordenadas de la palma
                for index in palm_points:
                    x = int(hand_landmarks.landmark[index].x * width)
                    y = int(hand_landmarks.landmark[index].y * height)
                    cordinates_palm.append([x, y])
                
                # coordenadas de las puntas de los dedos
                for index in fingertips_points:
                    x = int(hand_landmarks.landmark[index].x * width)
                    y = int(hand_landmarks.landmark[index].y * height)
                    cordinates_ft.append([x, y])
                
                # coordenadas de la base de los dedos
                for index in finger_base:
                    x = int(hand_landmarks.landmark[index].x * width)
                    y = int(hand_landmarks.landmark[index].y * height)
                    cordinates_fb.append([x, y])
                    
                # si el pulgar esta levantado
                if len(cordinates_thumb) == len(thumb_points):
                    p1 = np.array(cordinates_thumb[0])
                    p2 = np.array(cordinates_thumb[1])
                    p3 = np.array(cordinates_thumb[2])

                    l1 = np.linalg.norm(p2 - p3)
                    l2 = np.linalg.norm(p1 - p3)
                    l3 = np.linalg.norm(p1 - p2)

                    value = (l1**2 + l3**2 - l2**2) / (2 * l1 * l3)
                    value = min(1, max(-1, value))

                    angle = degrees(acos(value))
                    pulgar = angle > 140

                # si los otros dedos estan levantados
                nx, ny = palm_centroid(cordinates_palm)
                cv2.circle(frame, (nx, ny), 3, (0, 255, 0), 5)
                cordinates_centroid = np.array([nx, ny])
                coordinates_ft = np.array(cordinates_ft)
                coordinates_fb = np.array(cordinates_fb)
                
                if len(cordinates_ft) == 4:
                    d_centroid_ft = np.linalg.norm(cordinates_centroid - cordinates_ft, axis=1)

                if len(cordinates_fb) == 4:
                    d_centroid_fb = np.linalg.norm(cordinates_centroid - cordinates_fb, axis=1)
                    dif = d_centroid_ft - d_centroid_fb
                    fingers = dif > 0
                    fingers = np.append(pulgar, fingers)
                    total_fingers += np.count_nonzero(fingers == True)  # sumar dedos detectados para esta mano

                # dibujo
                mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing_styles.get_default_hand_landmarks_style(),
                    mp_drawing_styles.get_default_hand_connections_style()
                )

            # suavizado
            fingers_history.append(total_fingers)
            if len(fingers_history) > 5:
                fingers_history.pop(0)
            counter_smoothed = str(int(np.median(fingers_history)))

        cv2.rectangle(frame, (0, 0), (80, 80), (125, 220, 0), -1)
        cv2.putText(frame, counter_smoothed, (15, 65), 1, 5, (255, 255, 255), 2)
        
        cv2.imshow("Ojo Vigilante", frame)
        
        k = cv2.waitKey(1) & 0xFF
        if not cv2.getWindowProperty("Ojo Vigilante", cv2.WND_PROP_VISIBLE):
            break
        if k == ord('f') or k == 27:
            break
        
cap.release()
cv2.destroyAllWindows()
