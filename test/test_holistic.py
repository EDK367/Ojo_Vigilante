import cv2
import mediapipe as mp

mp_drawing = mp.solutions.drawing_utils
mp_holistic = mp.solutions.holistic
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

shoulder_indices = [11, 12] 
shoulder_coords = []  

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
            mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=1),
            mp_drawing.DrawingSpec(color=(57, 143, 0), thickness=2)
        )

        # Dibuja los landmarks de la postura
        mp_drawing.draw_landmarks(
            frame, results.pose_landmarks, mp_holistic.POSE_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(203, 192, 255), thickness=2, circle_radius=1),
            mp_drawing.DrawingSpec(color=(203, 192, 255), thickness=2)
        )

        if results.pose_landmarks is not None:
            shoulder_coords = []  
            for index in shoulder_indices:
                landmark = results.pose_landmarks.landmark[index]
                h, w, _ = frame.shape
                coords = (int(landmark.x * w), int(landmark.y * h))
                shoulder_coords.append(coords)  # Agregar las coordenadas al array

            print(f"Coordenadas de los hombros: {shoulder_coords}")

            for coord in shoulder_coords:
                cv2.circle(frame, coord, 5, (0, 255, 255), -1)

        cv2.imshow("Ojo Vigilante", frame)

        k = cv2.waitKey(1) & 0xFF
        if not cv2.getWindowProperty("Ojo Vigilante", cv2.WND_PROP_VISIBLE):
            break
        if k == ord('f') or k == 27:
            break

cap.release()
cv2.destroyAllWindows()
