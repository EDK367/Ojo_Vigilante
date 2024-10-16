# importamos cv2 y mediapipe luego de instalarlos
import cv2
import mediapipe as mp
import numpy as np
import matplotlib.pyplot as plt
import time
from collections import deque
from app.alerts.lvl1 import alert_lvl_one
from app.alerts.lvl2 import alert_lvl_two
from app.alerts.lvl3 import alert_lvl_three
from app.alerts.lvl4 import alert_lvl_four
from function.function_points import aspect_ratio, average, calculate_distance
from tools.drawing import drawing_triangle, plotting_imgMouth, plotting_imgEyes
# estas 2 funciones estan para recolectar informacion en tiempo real
# posible eliminacion 
from function.mouthG import plotting_mouth
from function.eyesG import plotting_eyes

#name = input("Ingrese su nombre: ")

# declaracion de variables para el dibujo de los 468 puntos
mp_drawing = mp.solutions.drawing_utils
mp_holistic = mp.solutions.holistic
mp_face_mesh = mp.solutions.face_mesh

# LOS PUNTOS ESTAN EN LAS IMAGENES DE AHI SE LLENA LOS ARRAY
# los puntos para poder definir los ojos tanto izquierdo como derecho y boca
index_left_eye = [33, 160, 158, 133, 153, 144]
index_right_eye = [362, 385, 387, 263, 373, 380]
index_mouth = [61, 37, 267, 291, 314, 84]
# los puntos para poder definir hombros y nariz
index_shoulder = [11, 12]
index_shoulder_and_nose = [0, 11, 12]
# realizamos la captura de la camara
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
# configuracion de ancho y alto
# cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)  # Ancho deseado
# cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)  # Alto deseado

# variables para poder llevar el control de los datos
YAWN_ACTIVETE = 0.60
NUM_FRAME_YAWN = 30
aux_counter_mouth = 0

CLOSED_EYE = 0.20
NUM_FRAME_CLOSED = 5
aux_counter_eye = 0

DOZING_OFF = 60
NUM_FRAME_DOZZING = 2
aux_counter_dozzing = 0


longBlinks = 0 # microsueños
shortBlinks = 0 # parpadeos 
yawns = 0 # bostezos
nodding_off = 0 # cabeceos
rubs = 0 # frotaciones de ojos
# variables para llevar el control de datos
distance_shoulder_nose = 0
line1 = [] # boca
line2 = [] # ojos
pts_mouth = deque(maxlen=64)
pts_eyes = deque(maxlen=64)
pts_mouthImg = []
pts_eyesImg = []
iM = 0
iE = 0
# creando ventana
cv2.namedWindow('Ojo Vigilante', cv2.WINDOW_NORMAL)

# contadores auxiliares
blinks_aux = 0
yawns_aux = 0
rubs_aux = 0
longblinks_aux = 0
nodding_off_aux = 0
#variables para alertas
alert_active = False
start_time = time.time()

def alerts_controller():
    global blinks_aux, yaws_aux, rubs_aux, longblinks_aux, nodding_off_aux, alert_active

    if blinks_aux >= 15 or yaws_aux >= 2:
        print("activando alerta 1")
        activate_alert(1)
        
    elif rubs_aux >= 3 or yaws_aux >= 3:
        print("activando alerta 2")
        activate_alert(2)
        
    elif rubs_aux >= 5 or yaws_aux >= 6 or nodding_off_aux >= 4:
        print("activando alerta 3")
        activate_alert(3)
        
    elif longblinks_aux == 1:
        print("activando alerta 4")
        activate_alert(4)

    else:
        print("todo bien B)")
    # reiniciando contadores auxiliares 
    blinks_aux = 0
    yaws_aux = 0
    rubs_aux = 0
    longblinks_aux = 0
    
def activate_alert(level):
    global alert_active
    alert_active = True #activando alertas
    print("activando alerta nivel: ", level)
    if level == 1:
        alert_lvl_one(True)
    elif level == 2:
        alert_lvl_two(True)
    elif level == 3:
        alert_lvl_three(True)
    elif level == 4:
        alert_lvl_four(True)
    
try:
    # configuramos todos los datos necesarios para la captura de la camara
    with mp_face_mesh.FaceMesh(
        static_image_mode = False, # al ser un video no se necesita que este activo
        max_num_faces = 3, # cuantas caras deseamos ver en este caso solo 1
        refine_landmarks=True, # mejora la captura de ojos y boca
        min_detection_confidence=0.8,  # aumenta el umbral para mejorar la precision
        min_tracking_confidence=0.9    # mejora el seguimiento después de la deteccion inicial
    ) as face_mesh, mp_holistic.Holistic(
            static_image_mode = False, 
            model_complexity = 1
    ) as holistic:
        
        # while para evitar errores, verifica si todo funciona
        while True:
            ret, frame = cap.read()
            if ret == False:
                break
            frame = cv2.flip(frame, 1) # modo espejo
            # altura y ancho segun el frame
            # obteniendo los tamanios de la ventana actual 
            # intentar obtener el tamaño de la ventana si existe
            try:
                screenWidth = cv2.getWindowImageRect('Ojo Vigilante')[2]  # ancho
                screenHeight = cv2.getWindowImageRect('Ojo Vigilante')[3]  # alto
            except cv2.error:
                # Si no se puede obtener el tamaño, usar valores predeterminados
                screenWidth, screenHeight = frame.shape[1], frame.shape[0]

            # redimensionar el frame basado en el tamaño de la ventana
            frame = cv2.resize(frame, (screenWidth, screenHeight))
        
            # definiendo las medidas del rectangulo
            xInicio, YInicio = 0, int(screenHeight*0.85)
            XFin, YFin = int(screenWidth*0.20), screenHeight
        
            # LOGICA PARA PODER REALIZAR EL FACE_MESH AND HOLISTIC
            # asignacion de colores
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) # colores en formato rgb
            results = face_mesh.process(frame_rgb)
            results_holistic = holistic.process(frame_rgb)
            # CONTROL DE CORDENADAS DE LOS DISTINTOS COMPONENTES
            # cordenadas para los puntos importantes
            cordinate_yawn = []
            coordinate_left_eye = []
            coordinate_right_eye = []
            coordinate_shoulder_nose = []
            
            if time.time() - start_time >= 30: # cada 30 segundos se llama a la funcion de las alertas
                if not alert_active:
                    alerts_controller()  # revisando si alguna alerta se activa
                
                start_time = time.time()# reiniciando el contador de tiempo
                alert_active = False  # limpiar var si no hay alerta activa
            
            # rostro # FACEMESH_CONTOURS # FACEMESH_TESSELATION
            mp_drawing.draw_landmarks(
                frame, results_holistic.face_landmarks, mp_holistic.FACEMESH_TESSELATION,
                mp_drawing.DrawingSpec(color = (255, 255, 0), thickness = 1, circle_radius = 1),
                mp_drawing.DrawingSpec(color = (255, 0, 0), thickness = 1)
            )
        
            # mano izquierda
            mp_drawing.draw_landmarks(
                frame, results_holistic.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
                mp_drawing.DrawingSpec(color = (255, 255, 0), thickness = 2, circle_radius = 1),
                mp_drawing.DrawingSpec(color = (255, 0, 0), thickness = 2)
            )
        
            # mano derecha
            mp_drawing.draw_landmarks(
                frame, results_holistic.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
                mp_drawing.DrawingSpec(color = (0, 255, 0), thickness = 2, circle_radius = 1),
                mp_drawing.DrawingSpec(color = (57, 143, 0), thickness = 2)
            )
            # postura
            mp_drawing.draw_landmarks(
                frame, results_holistic.pose_landmarks, mp_holistic.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color = (203, 192, 255), thickness = 2, circle_radius = 1),
                mp_drawing.DrawingSpec(color = (203, 192, 255), thickness = 2)
            )
            
            # logica para componentes que incluyen el cuerpo
            if results_holistic.pose_landmarks is not None:
                # variables auxiliares
                x_shoulder = []
                y_shoulder = []
                x_shoulder_nose = []
                y_shoulder_nose = []
                # for para obtener el punto medio de hombros
                for index in index_shoulder:
                    x = int(results_holistic.pose_landmarks.landmark[index].x * screenWidth)
                    y = int(results_holistic.pose_landmarks.landmark[index].y * screenHeight)
                    x_shoulder.append(x)
                    y_shoulder.append(y) 
                # for para obtener los puntos de nariz y hombro
                for index in index_shoulder_and_nose:
                    x = int(results_holistic.pose_landmarks.landmark[index].x * screenWidth)
                    y = int(results_holistic.pose_landmarks.landmark[index].y * screenHeight)
                    x_shoulder_nose.append(x)
                    y_shoulder_nose.append(y)          
                average_shoulder_x = average(x_shoulder[0], x_shoulder[1])
                average_shoulder_y = average(y_shoulder[0], y_shoulder[1])
                x_shoulder_nose.append(average_shoulder_x)
                y_shoulder_nose.append(average_shoulder_y)
                # NOTA PARA LOS PUNTOS
                # se tiene 8 datos donde se dividen 4 del eje X y 4 del eje Y
                # nose (0, 4), shoulderRight (1, 5)
                # shoulderLeft (2, 6), shoulderCenter(3, 7)
                coordinate_shoulder_nose = x_shoulder_nose + y_shoulder_nose
                #print(coordinates_points)
                
                # declaracion de puntos
                point1 = (int(coordinate_shoulder_nose[0]), int(coordinate_shoulder_nose[4])) # nose
                point2 = (int(coordinate_shoulder_nose[1]), int(coordinate_shoulder_nose[5])) # shoulder right
                point3 = (int(coordinate_shoulder_nose[2]), int(coordinate_shoulder_nose[6])) # shoulder left
                point_center = (int(coordinate_shoulder_nose[3]), int(coordinate_shoulder_nose[7])) # shoulder center
                distance_shoulder_nose = calculate_distance(point1, point_center)
                drawing_triangle(frame, point1, point2, point3, point_center)
                # este if servira para los cabeceos
                if distance_shoulder_nose < DOZING_OFF:
                    aux_counter_dozzing += 1
                else:
                    if aux_counter_dozzing >= NUM_FRAME_DOZZING:
                        aux_counter_dozzing = 0
                        nodding_off += 1
                    else: 
                        aux_counter_dozzing = 0
            # logica para los componentes que incluyen la cara
            if results.multi_face_landmarks is not None:
                # for para la malla facial
                for face_landmarks in results.multi_face_landmarks:
                    mp_drawing.draw_landmarks(frame, face_landmarks,
                        mp_face_mesh.FACEMESH_CONTOURS,
                        mp_drawing.DrawingSpec(color = (0, 128, 0), thickness = 1, circle_radius = 1), # landmarks
                        mp_drawing.DrawingSpec(color = (255, 255, 255), thickness = 1)) # circle
                
                # este for es para los ojos
                for face_landmarks in results.multi_face_landmarks: # este for sirve para mantener ambos datos independientes
                    for index in index_left_eye:
                        x = int(face_landmarks.landmark[index].x * screenWidth)
                        y = int(face_landmarks.landmark[index].y * screenHeight)
                        coordinate_left_eye.append([x,y])
                        cv2.circle(frame, (x,y), 2, (100, 100, 100), 1)
                        cv2.circle(frame, (x,y), 1, (128, 0, 250), 1)
                    for index in index_right_eye:
                        x = int(face_landmarks.landmark[index].x * screenWidth)
                        y = int(face_landmarks.landmark[index].y * screenHeight)
                        coordinate_right_eye.append([x,y])
                        cv2.circle(frame, (x,y), 2, (0, 0, 0), 1)
                        cv2.circle(frame, (x,y), 1, (0, 45, 0), 1)
                left_eye = aspect_ratio(coordinate_left_eye)
                right_eye = aspect_ratio(coordinate_right_eye)
                total_eye = (right_eye + left_eye) / 2

                # este for es para la boca
                for face_landmarks in results.multi_face_landmarks:
                    for index in index_mouth:
                        x = int(face_landmarks.landmark[index].x * screenWidth)
                        y = int(face_landmarks.landmark[index].y * screenHeight)
                        cordinate_yawn.append([x,y])
                        cv2.circle(frame, (x, y), 2, (255, 0, 255), 1)
                total_yawn = aspect_ratio(cordinate_yawn)

                # este if servira para los bostezos
                if total_yawn > YAWN_ACTIVETE:
                        aux_counter_mouth += 1
                else:
                    if aux_counter_mouth >= NUM_FRAME_YAWN:
                        aux_counter_mouth = 0
                        yawns += 1
                    else:
                        aux_counter_mouth = 0
                # este if servira para los microsueños
                if total_eye < CLOSED_EYE:
                        aux_counter_eye += 1
                else:
                    if aux_counter_eye >= NUM_FRAME_CLOSED:
                        aux_counter_eye = 0
                        shortBlinks += 1
                    else: 
                        aux_counter_eye = 0
                # almacenar los datos
                pts_mouth.append(total_yawn) 
                pts_mouthImg.append(total_yawn)
                pts_eyes.append(total_eye)
                pts_eyesImg.append(total_eye)
                
                #pintando el rectangulo en el frame
                cv2.rectangle(frame, (xInicio, YInicio), (XFin, YFin), (0, 0, 0), -1)
                # mostrando los contadores en el frame
                cv2.putText(frame, "Parpadeos Largos: "+ str(longBlinks), (5, screenHeight - 95), cv2.FONT_HERSHEY_COMPLEX_SMALL, 0.85, (255, 255, 0), 0, cv2.LINE_AA)
                cv2.putText(frame, "Parpadeos Cortos: "+ str(shortBlinks), (5, screenHeight - 75), cv2.FONT_HERSHEY_COMPLEX_SMALL, 0.85, (255, 255, 0), 0, cv2.LINE_AA)
                cv2.putText(frame, "Bostezos: "+ str(yawns), (5, screenHeight - 55), cv2.FONT_HERSHEY_COMPLEX_SMALL, 0.85, (255, 255, 0), 0, cv2.LINE_AA)
                cv2.putText(frame, "Cabeceos: "+ str(nodding_off), (5, screenHeight - 35), cv2.FONT_HERSHEY_COMPLEX_SMALL, 0.85, (255, 255, 0), 0, cv2.LINE_AA)
                cv2.putText(frame, "Frotaciones de ojos: "+ str(rubs), (5, screenHeight - 15), cv2.FONT_HERSHEY_COMPLEX_SMALL, 0.85, (255, 255, 0), 0, cv2.LINE_AA)
          
            # logica para poder cerrar lo que es el frame de la camara
            cv2.imshow("Ojo Vigilante", frame) # nombre del frame
            
            if len(pts_mouth) > 64: # se verifican los 64 datos
                line1 = plotting_mouth(pts_mouth, line1)
            iM += 1
            
            if len(pts_eyes) > 64: # se verifican los 64 datos
                line2 = plotting_eyes(pts_eyes, line2)
            iE += 1
            k = cv2.waitKey(1) & 0xFF
            # if para poder cerrar el programa al presionar...
            # la letra 102 del codigo ascci en esta caso es f
            # O también puedes usar esta línea para verificar la visibilidad de la ventana
            if not cv2.getWindowProperty("Ojo Vigilante", cv2.WND_PROP_VISIBLE):
                plt.close('all')
                break
            if k == ord('f') or k == 27:
                plt.close('all')
                break
            
# captura y destruccion de la camara
finally:
    cap.release()
    cv2.destroyAllWindows()
    plt.close('all')
     # graficar y guardar la imagen final después de que el bucle ha terminado
    #if name:
     #   plotting_imgMouth(pts_mouthImg, name) 
      # plotting_imgEyes(pts_eyesImg, name)