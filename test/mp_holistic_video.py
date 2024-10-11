import numpy as np
import cv2
import mediapipe as mp

def average(x, y):
    return (x + y) / 2

def calculate_distance(punto1, punto2):
    return np.sqrt((punto2[0] - punto1[0])**2 + (punto2[1] - punto1[1])**2)

mp_drawing = mp.solutions.drawing_utils
mp_holistic = mp.solutions.holistic
mp_drawing_styles = mp.solutions.drawing_styles
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

index_shoulder = [11, 12]  
index_nose = [0]
index_points = [0, 11, 12]
coordinates_points = []
coordinate_shoulder = []
index_thumb = [1, 2, 3, 4]
with mp_holistic.Holistic(
        static_image_mode=False, 
        model_complexity=2
) as holistic:

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)
        
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = holistic.process(frame_rgb)

        # Dibuja los landmarks del rostro
        mp_drawing.draw_landmarks(
            frame, results.face_landmarks, mp_holistic.FACEMESH_TESSELATION,
            mp_drawing.DrawingSpec(color=(255, 255, 0), thickness=1, circle_radius=1),
            mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=1)
        )
        
        # Dibuja los landmarks de la mano izquierda
        mp_drawing.draw_landmarks(
            frame, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(255, 255, 0), thickness=2, circle_radius=1),
            mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
        )
        
        # Dibuja los landmarks de la mano derecha
        mp_drawing.draw_landmarks(
            frame, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
            mp_drawing_styles.get_default_hand_landmarks_style(),
            mp_drawing_styles.get_default_hand_connections_style()
        )
        
        
        # Dibuja los landmarks de la postura
        mp_drawing.draw_landmarks(
            frame, results.pose_landmarks, mp_holistic.POSE_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(203, 192, 255), thickness=2, circle_radius=1),
            mp_drawing.DrawingSpec(color=(203, 192, 255), thickness=2)
        )
              
        if results.right_hand_landmarks:
            h, w, _ = frame.shape  # Obtener las dimensiones del fotograma

            # Iterar sobre los landmarks de la mano derecha
            for index, landmark in enumerate(results.right_hand_landmarks.landmark):
                x = int(landmark.x * w)  
                y = int(landmark.y * h)  
              
              
              
              
              
              
              
              
              
        if results.pose_landmarks is not None:
            x_shoulder = []
            y_shoulder = []
            x_nose = []
            y_nose = []
            x_points = []
            y_points = []

            for index in index_shoulder:
                h, w, _ = frame.shape
                x = int(results.pose_landmarks.landmark[index].x * w)
                y = int(results.pose_landmarks.landmark[index].y * h)
                x_shoulder.append(x)
                y_shoulder.append(y)
                
            for index in index_nose:
                h, w, _ = frame.shape
                x = int(results.pose_landmarks.landmark[index].x * w)
                y = int(results.pose_landmarks.landmark[index].y * h)
                x_nose.append(x)
                y_nose.append(y)
            # for para los puntos de la nariz y hombros
            for index in index_points:
                h, w, _ = frame.shape
                x = int(results.pose_landmarks.landmark[index].x * w)
                y = int(results.pose_landmarks.landmark[index].y * h)
                x_points.append(x)
                y_points.append(y)
            
            # punto medio 
            midS_x = average(x_shoulder[0], x_shoulder[1])
            x_points.append(int(midS_x))
            midS_y = average(y_shoulder[0], y_shoulder[1])
            y_points.append(int(midS_y))
            
            total_shoulder = average(midS_x, midS_y)
            coordinate_shoulder.append(total_shoulder)
            
            coordinates_points = x_points + y_points
            #print(coordinates_points)
        
            
            cv2.circle(frame, (int(x_nose[0]), int(y_nose[0])), 5, (255, 255, 255), -1)
            cv2.circle(frame, (int(midS_x), int(midS_y)), 5, (255, 255, 255), -1)  

            point1 = (coordinates_points[0], coordinates_points[4])
            point2 = (coordinates_points[1], coordinates_points[5])
            point3 = (coordinates_points[2], coordinates_points[6])
            point_center = (coordinates_points[3], coordinates_points[7])
            
            distance = calculate_distance(point1, point_center)
            #print(distance)
            
            # aca esta el triangulo
            cv2.line(frame, point1, point2, (255, 255, 255), thickness=2)
            cv2.line(frame, point2, point3, (255, 255, 255), thickness=2)
            cv2.line(frame, point3, point1, (255, 255, 255), thickness=2)
            cv2.line(frame, point1, point_center, (255, 255, 255), thickness=2)
        cv2.imshow("Ojo Vigilante", frame)
        
        k = cv2.waitKey(1) & 0xFF
        if not cv2.getWindowProperty("Ojo Vigilante", cv2.WND_PROP_VISIBLE):
            break
        if k == ord('f') or k == 27:
            break

cap.release()
cv2.destroyAllWindows()
