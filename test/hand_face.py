import numpy as np 
import cv2
import mediapipe as mp

def calculate_distance(punto1, punto2):
    return np.sqrt((punto2[0] - punto1[0])**2 + (punto2[1] - punto1[1])**2)

mp_drawing = mp.solutions.drawing_utils
mp_holistic = mp.solutions.holistic
mp_drawing_styles = mp.solutions.drawing_styles
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

index_finger = [9]
index_left_eye = [33]
index_right_eye = [362]
x_points_eye = []
y_points_eye = []
x_points_hand = []
y_points_hand = []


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
        
        mp_drawing.draw_landmarks(
            frame, results.face_landmarks, mp_holistic.FACEMESH_TESSELATION,
            mp_drawing.DrawingSpec(color=(255, 255, 0), thickness=1, circle_radius=1),
            mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=1)
        )
        
        # Dibuja los landmarks de la postura
        mp_drawing.draw_landmarks(
            frame, results.pose_landmarks, mp_holistic.POSE_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(203, 192, 255), thickness=2, circle_radius=1),
            mp_drawing.DrawingSpec(color=(203, 192, 255), thickness=2)
        )

        if results.face_landmarks is not None:
            for index in index_right_eye:
                h, w, _ = frame.shape
                x = int(results.face_landmarks.landmark[index].x * w)
                y = int(results.face_landmarks.landmark[index].y * h) 
                x_points_eye.append(x)
                y_points_eye.append(y)
                    
            #print(x_points, " ", y_points)
        
        
        
        
        cv2.imshow("Ojo Vigilante", frame)
        
        k = cv2.waitKey(1) & 0xFF
        if not cv2.getWindowProperty("Ojo Vigilante", cv2.WND_PROP_VISIBLE):
            break
        if k == ord('f') or k == 27:
            break

cap.release()
cv2.destroyAllWindows()  