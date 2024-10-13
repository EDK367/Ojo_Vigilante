import numpy as np 
import cv2
import mediapipe as mp


mp_drawing = mp.solutions.drawing_utils
mp_holistic = mp.solutions.holistic
mp_drawing_styles = mp.solutions.drawing_styles
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

index_left_eye = [145]
index_right_eye = [374]
index_hand = [8]
x_points_eye = []
y_points_eye = []
x_points_hand = []
y_points_hand = []

rub_activate = 40 #pixeles minimos para activar la frotacion de ojos
rubs = 0 #conteo de frotaciones
rubbing = False #bandera para indicar si hay frotacion

#funcion para calcular la distancia entre los puntos de ojos y manos
def calculate_distance(p1, p2):
    return np.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)

#funcion para verificar y aumentar frotaciones (para ahorrar como 140 lineas de codigo jsjsj)
#parametros:
    #boolean(ojo): true -> derecho, false -> izquierdo
    #boolean(mano): true -> derecha, false -> izquierda
def rubs_controller(eye_right, hand_right):
    tmp1=""
    tmp2=""
    
    if hand_right:
        tmp1 = results.right_hand_landmarks
    else:
        tmp1 = results.left_hand_landmarks
        
    if results.face_landmarks is not None and tmp1 is not None:
        h, w, _ = frame.shape
        if eye_right:
            tmp2= index_right_eye
        else: 
            tmp2= index_left_eye
        #obteniendo coordendas del ojo derecho/izquierdo
        for index in tmp2:
            x_eye = int(results.face_landmarks.landmark[index].x * w)
            y_eye = int(results.face_landmarks.landmark[index].y * h)
            
        #obteniendo coordenadas de la mano derecha/izquierda
        for index in index_hand:
            x_hand = int(tmp1.landmark[index].x * w)
            y_hand = int(tmp1.landmark[index].y * h)
        
        #calculando la distancia entre puntos
        distance = calculate_distance((x_eye, y_eye), (x_hand, y_hand))
            
        if distance < rub_activate:
            return True       
        else:
            return False

with mp_holistic.Holistic(
    static_image_mode = False,
    model_complexity = 2
) as holistic:
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)
        
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = holistic.process(frame_rgb)
        
        # dibujando mano izquierda
        mp_drawing.draw_landmarks(
            frame, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(0, 165, 255), thickness=2, circle_radius=1),
            mp_drawing.DrawingSpec(color=(144, 238, 144), thickness=2)
        )
        
        # dibujando mano derecha
        mp_drawing.draw_landmarks(
            frame, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(0, 165, 255), thickness=2, circle_radius=1),
            mp_drawing.DrawingSpec(color=(144, 238, 144), thickness=2)
        )
        
        # dibujando cara
        mp_drawing.draw_landmarks(
            frame, results.face_landmarks, mp_holistic.FACEMESH_TESSELATION,
            mp_drawing.DrawingSpec(color=(0, 165, 255), thickness=1, circle_radius=1),
            mp_drawing.DrawingSpec(color=(144, 238, 144), thickness=1)
        )
        
        #llamando a funcion que controla frotaciones con ojo izquierdo/derecho, mano izquierda/derecha
        if (rubs_controller(True, True) or rubs_controller(True, False) or rubs_controller(False, False) or rubs_controller(False, True)):
            #si no habia frotacion y se detecta que ya hay 
            if not rubbing:
                rubbing = True# se activa la bandera
                print("activando frotacion")        
        else:#cuando ya no se detecte la frotacion       
            if rubbing:
                rubbing = False#se desactiva la bandera
                rubs += 1#y se incrementan las frotaciones, simulando el contacto prolongado
                print("desactivando frotacion")
                
        cv2.putText(frame, "Frotaciones: "+ str(rubs), (5, 25), cv2.FONT_HERSHEY_COMPLEX_SMALL, 0.85, (255, 255, 0), 0, cv2.LINE_AA)
                
        cv2.imshow("Ojo Vigilante", frame)
        
        k = cv2.waitKey(1) & 0xFF
        if not cv2.getWindowProperty("Ojo Vigilante", cv2.WND_PROP_VISIBLE):
            break
        if k == ord('f') or k == 27:
            break

cap.release()
cv2.destroyAllWindows()