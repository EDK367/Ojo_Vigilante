# aca se ara la prueba individual de contenos de los ojos
import cv2
import mediapipe as mp
import numpy as np




def eye_aspect_ratio(coordinates):
    # estas coordenadas son los de la formula solo que con arrays
    d_A = np.linalg.norm(np.array(coordinates[1]) - np.array(coordinates[5]))
    d_B = np.linalg.norm(np.array(coordinates[2]) - np.array(coordinates[4]))
    d_C = np.linalg.norm(np.array(coordinates[0]) - np.array(coordinates[3]))

    return (d_A + d_B) / (2 * d_C)

mp_face_mesh = mp.solutions.face_mesh
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

index_left_eye = [33, 160, 158, 133, 153, 144]
index_right_eye = [362, 385, 387, 263, 373, 380]

index_left_iris = [474, 475, 476, 477]  
index_right_iris = [469, 470, 471, 472]

CLOSED_EYE = 0.225
NUM_FRAME1 = 5
aux_counter = 0
blink_counter = 0
with mp_face_mesh.FaceMesh(
    static_image_mode=False, 
    max_num_faces=1,
    min_detection_confidence=0.5) as face_mesh:

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)
        height, width, _ = frame.shape 
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(frame_rgb)

        coordinate_left_eye = []
        coordinate_right_eye = []

        if results.multi_face_landmarks is not None:
            for face_landmarks in results.multi_face_landmarks:
                for index in index_left_eye:
                    x = int(face_landmarks.landmark[index].x * width)
                    y = int(face_landmarks.landmark[index].y * height)

                    coordinate_left_eye.append([x,y])#optener punto

                    cv2.circle(frame, (x, y), 2, (0, 255, 255), 1)
                    cv2.circle(frame, (x, y), 1, (128, 0, 250), 1)

                for index in index_right_eye:
                    x = int(face_landmarks.landmark[index].x * width)
                    y = int(face_landmarks.landmark[index].y * height)
                    coordinate_right_eye.append([x,y])#optener point
                    cv2.circle(frame, (x, y), 2, (0, 255, 255), 1)
                    cv2.circle(frame, (x, y), 1, (128, 0, 250), 1)

                left_eye = eye_aspect_ratio(coordinate_left_eye)
                right_eye = eye_aspect_ratio(coordinate_right_eye)

                #print("ojo izquierdo ", left_eye, "ojo derecho ",right_eye)

                total_eye = (right_eye + left_eye) / 2

                print("El total es ", total_eye)

                # aca esta lo del medio
                if total_eye < CLOSED_EYE:
                    aux_counter += 1
                    #print("Ojo cerrado")
                    #print(aux_counter)
                else:
                    if aux_counter >= NUM_FRAME1:
                        aux_counter = 0
                        blink_counter += 1
                       # print("conteo: ", blink_counter)

        cv2.imshow("EYE", frame) 
        k = cv2.waitKey(1) & 0xFF
        if k == 102:  
            break

cap.release()
cv2.destroyAllWindows()
