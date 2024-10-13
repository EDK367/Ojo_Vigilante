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

rubbing = False
rub_activate = 15
rubs = 0

#funcion para calcular la distancia entre los puntos de ojos y manos
def calculate_distance(p1, p2):
    return np.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)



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
        
        #verificando ojo derecho y mano derecha
        if results.face_landmarks is not None and results.left_hand_landmarks is not None:
            h, w, _ = frame.shape
            
            #obteniendo coordendas del ojo izquierdo
            for index in index_right_eye:
                x_left_eye = int(results.face_landmarks.landmark[index].x * w)
                y_left_eye = int(results.face_landmarks.landmark[index].y * h)
            
            #obteniendo coordenadas de la mano
            for index in index_hand:
                x_hand = int(results.left_hand_landmarks.landmark[index].x * w)
                y_hand = int(results.left_hand_landmarks.landmark[index].y * h)
            
            distance = calculate_distance((x_left_eye, y_left_eye), (x_hand, y_hand))
            
            if distance < rub_activate:
                rubbing = True
                rubs+=1        
            else:
                rubbing=False
        
        #verificando ojo izquierdo y mano izquierda
        if results.face_landmarks is not None and results.right_hand_landmarks is not None:
            h, w, _ = frame.shape
            
            #obteniendo las coordenadas del ojo derecho
            for index in index_left_eye:  
                x_right_eye = int(results.face_landmarks.landmark[index].x * w)
                y_right_eye = int(results.face_landmarks.landmark[index].y * h) 
    
            #obteniendo las coordenadas de la mano
            for index in index_hand:
                x_hand = int(results.right_hand_landmarks.landmark[index].x * w)
                y_hand = int(results.right_hand_landmarks.landmark[index].y * h)

            # con las coordenadas obtenidas se calcula la distancia
            distance = calculate_distance((x_right_eye, y_right_eye), (x_hand, y_hand))
            
            if distance < rub_activate:
                rubbing = True
                rubs+=1
            else :
                rubbing = False

        cv2.putText(frame, "Frotaciones: "+ str(rubs), (5, 25), cv2.FONT_HERSHEY_COMPLEX_SMALL, 0.85, (255, 255, 0), 0, cv2.LINE_AA)
                
        cv2.imshow("Ojo Vigilante", frame)
        
        k = cv2.waitKey(1) & 0xFF
        if not cv2.getWindowProperty("Ojo Vigilante", cv2.WND_PROP_VISIBLE):
            break
        if k == ord('f') or k == 27:
            break

cap.release()
cv2.destroyAllWindows()

