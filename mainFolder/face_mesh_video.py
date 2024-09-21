# importamos cv2 y mediapipe luego de instalarlos
import cv2
import mediapipe as mp

# declaracion de variables para el dibujo de los 468 puntos
mp_face_mesh = mp.solutions.face_mesh
mp_drawing = mp.solutions.drawing_utils

# realizamos la captura de la camara
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
# configuracion de ancho y alto
#cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)  # Ancho deseado
#cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)  # Alto deseado


# configuramos todos los datos necesarios para la captura de la camara
with mp_face_mesh.FaceMesh(
    static_image_mode = False, # al ser un video no se necesita que este activo
    max_num_faces = 1, # cuantas caras deseamos ver en este caso solo 1
    min_detection_confidence=0.8,  # aumenta el umbral para mejorar la precision
    min_tracking_confidence=0.9    # mejora el seguimiento después de la deteccion inicial
    ) as face_mesh:
    
    # while para evitar errores, verifica si todo funciona
    while True:
        ret, frame = cap.read()
        if ret == False:
            break
        frame = cv2.flip(frame, 1) # modo espejo

        # LOGICA PARA PODER REALIZAR EL FACE_MESH
        # asignacion de colores
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) # colores en formato rgb
        results = face_mesh.process(frame_rgb)

        # dibujo de los puntos con el coloreado
        if results.multi_face_landmarks is not None:
            for face_landmarks in results.multi_face_landmarks:
                mp_drawing.draw_landmarks(frame, face_landmarks,
                    mp_face_mesh.FACEMESH_CONTOURS,
                    mp_drawing.DrawingSpec(color = (0, 128, 0), thickness = 1, circle_radius = 1), # landmarks
                    mp_drawing.DrawingSpec(color = (255, 255, 255), thickness = 1)) # circle

        # logica para poder cerrar lo que es el frame de la camara
        cv2.imshow("Ojo Vigilante", frame) # nombre del frame
        k = cv2.waitKey(1) & 0xFF
        # if para poder cerrar el programa al presionar...
        # la letra 102 del codigo ascci en esta caso es f
        if k == 102:
            break

# captura y destruccion de la camara
cap.release()
cv2.destroyAllWindows()
