import cv2
import mediapipe as mp
import numpy as np
import time
import configparser
from math import acos, degrees
import kivy
kivy.require('2.3.0')
from kivy.uix.screenmanager import Screen
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle
from function.function_points import palm_centroid, aspect_ratio
from data.sound_config import sound_config_welcome, face_no_detected, sound_option
from data.sound_config import front_face, eyes_config, mouth_config, analyzed_data
from function.calculate_average import CSVProcessor
# declaracion de variables de mediapipe
mp_drawing = mp.solutions.drawing_utils # dibujo
mp_drawing_styles = mp.solutions.drawing_styles # dibujo por default
mp_holistic = mp.solutions.holistic # holistic
mp_face_mesh = mp.solutions.face_mesh # face
mp_hands = mp.solutions.hands # hand

# declaracion de indices
index_left_eye = [33, 160, 158, 133, 153, 144]
index_right_eye = [362, 385, 387, 263, 373, 380]
index_mouth = [61, 37, 267, 291, 314, 84]

# declaracion de puntos de la mano
thumb_points = [1, 2, 4]
palm_points = [0, 1, 2, 5, 9, 13, 17]
fingertips_points = [8, 12, 16, 20]
finger_base = [6, 10, 14, 18]

# suavizado de conteo
fingers_history = []
# clase para NewFrame
class NewFrame(Screen):
    # funcion de ejecucion
    # bandera para controlar el estado del frame
    is_active_new = False
    is_active_sound = False
    def __init__(self, **kwargs):
        super(NewFrame, self).__init__(**kwargs)
        self.capture = cv2.VideoCapture(0, cv2.CAP_DSHOW) # captura de camara con cv2 
        # declaracion y configuracion de holistic y face_mesh (holistic por si sirve a futuro)
        self.holistic = mp_holistic.Holistic(static_image_mode=False,
            model_complexity=1)
        self.face_mesh = mp_face_mesh.FaceMesh(static_image_mode=False, 
            max_num_faces=1, 
            refine_landmarks=True, 
            min_detection_confidence=0.9,
            min_tracking_confidence=0.9)
        # declaracion y configuracion de hand
        self.hand = mp_hands.Hands(model_complexity=1,
            max_num_hands=2, 
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        # banderas
        self.sound = False
        
        # variables de configuracion
        self.total_config_eye = []
        self.total_config_mouth = []
        self.eyes = 0
        self.mouth = 0
        self.counter_smoothed = "_"
        self.timer_start = 0 # control de tiempo
        self.finger_activete_one = False # opcion 1
        self.finger_activete_two = False # opcion 2
        self.timer_start_eye = False # activacion del 1
        self.timer_start_mouth = False # activacion del 2
        # declaracion del layout
        layout = BoxLayout(orientation='vertical')
        # se declara un GridLayout para ver la opcion seleccionada y la metemos al layout
        option_layout = GridLayout(cols=6, size_hint=(1, 0.1))
        self.counter_option_label = Label(text=f"Opción: 0", font_size='20sp', color=(1, 1, 1, 1))
        reset_button = Button(text="Default", size_hint=(0.3, 0.3), size=(20, 20))
        option_layout.add_widget(self.counter_option_label)
        option_layout.add_widget(reset_button)
        reset_button.bind(on_release=self.go_reset)
        layout.add_widget(option_layout)
        
        # declaramos camara y la metemos en el layout
        self.video_widget = BoxLayout()
        layout.add_widget(self.video_widget)
        
        # declaramos un GridLayout para la informacion y los botones
        config_layout = GridLayout(cols=6, size_hint=(1, 0.2))
        self.config_eyes_label = Label(text="Ojos Sin Actualizar", font_size='15sp', color=(1, 1, 1, 1))
        self.config_mouth_label = Label(text="Boca Sin Actualizar", font_size='15sp', color=(1, 1, 1, 1))
        back_button = Button(text="Volver", size_hint=(0.3, 0.3), size=(100, 50))
        info_button = Button(text="Informacion", size_hint=(0.3, 0.3), size=(25, 25))
        confirm_button = Button(text="Confirmar", size_hint=(0.3, 0.3), size=(10, 10))
        
        back_button.bind(on_release=self.go_back)
        info_button.bind(on_release=self.go_info)
        confirm_button.bind(on_release=self.go_confirmation)
        
        config_layout.add_widget(back_button)
        config_layout.add_widget(self.config_eyes_label)
        config_layout.add_widget(self.config_mouth_label)
        config_layout.add_widget(info_button)
        config_layout.add_widget(confirm_button)
        
        self.texture = None  
        self.frame_count = 0  
        # variables auxilales de control de datos
        self.points_mouth = [] # boca
        self.points_eye = [] # ojos

        layout.add_widget(config_layout)
        self.add_widget(layout)  
        Clock.schedule_interval(self.update, 1.0 / 30.0)

          
    # logica de actualizacion del frame
    def update(self, dt):
        # if para verificar si la bandera esta activa
        if not NewFrame.is_active_new:
            return
        if NewFrame.is_active_sound:
            sound_config_welcome(True)
            NewFrame.is_active_sound = False
        ret, frame = self.capture.read()
        if not ret:
            return
        
        frame = cv2.flip(frame, 1) # espejo en horizontal
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) # color
        results_holistic = self.holistic.process(frame_rgb) # cuerpo, cara, manos
        results_face_mesh = self.face_mesh.process(frame_rgb) # cara
        results_hands = self.hand.process(frame_rgb)
        
        # if para activar la personalizacion
        if self.finger_activete_one or self.finger_activete_two:
            if self.finger_activete_one:
                print(len(self.total_config_eye), self.finger_activete_one, self.finger_activete_two)
                self.update_eyes(frame, results_face_mesh)
            elif self.finger_activete_two:
                print(len(self.total_config_mouth), self.finger_activete_one, self.finger_activete_two)
                self.update_mouth(frame, results_face_mesh)
        else:
            # funcion para opcion de configuracion
            self.hand_counter_option(frame, results_hands)
        
        # verificacion si ya se tiene los datos para actualizar 
        if len(self.total_config_eye) > 65:
            np.savetxt(f"home\data\documents\config_eye.csv", self.total_config_eye, delimiter=";", fmt='%f')
            self.total_config_eye = []
            self.finger_activete_one = False
            self.timer_start_eye = False
            self.finger_activete_two = False
            self.timer_start_mouth = False
            self.config_eyes_label.text = "Ojos Actualizados"
            analyzed_data(True)
        
        if len(self.total_config_mouth) > 140:
            np.savetxt(f"home\data\documents\config_mouth.csv", self.total_config_mouth, delimiter=";", fmt='%f')
            self.total_config_mouth = []
            self.finger_activete_two = False
            self.timer_start_mouth = False
            self.finger_activete_one = False
            self.timer_start_eye = False
            self.config_mouth_label.text = "Boca Actualizada"
            analyzed_data(True)
            
        self.texture = self._create_texture(frame)
        self.on_draw() 
        
        self.counter_option_label.text = f"Opción: {(self.counter_smoothed)}"
        
        self.frame_count += 1

    # logica para la comprobacion de datos
    def hand_counter_option(self, frame, results_hands):
        screenWidth, screenHeight= frame.shape[1], frame.shape[0]
        total_fingers = 0  
        if results_hands.multi_hand_landmarks:
            for hand_landmarks in results_hands.multi_hand_landmarks:
                cordinates_thumb = []
                cordinates_palm = []
                cordinates_ft = []
                cordinates_fb = []
                # coordenadas del pulgar
                for index in thumb_points:
                    x = int(hand_landmarks.landmark[index].x * screenWidth)
                    y = int(hand_landmarks.landmark[index].y * screenHeight)
                    cordinates_thumb.append([x, y])
                
                # coordenadas de la palma
                for index in palm_points:
                    x = int(hand_landmarks.landmark[index].x * screenWidth)
                    y = int(hand_landmarks.landmark[index].y * screenHeight)
                    cordinates_palm.append([x, y])
                
                # coordenadas de las puntas de los dedos
                for index in fingertips_points:
                    x = int(hand_landmarks.landmark[index].x * screenWidth)
                    y = int(hand_landmarks.landmark[index].y * screenHeight)
                    cordinates_ft.append([x, y])
                
                # coordenadas de la base de los dedos
                for index in finger_base:
                    x = int(hand_landmarks.landmark[index].x * screenWidth)
                    y = int(hand_landmarks.landmark[index].y * screenHeight)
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
                cordinates_ft = np.array(cordinates_ft)
                cordinates_fb = np.array(cordinates_fb)
                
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
            self.counter_smoothed = str(int(np.median(fingers_history)))
            
            # cronometro para configurar boca
            print(self.counter_smoothed)
            
            if total_fingers == 1:   
                if not self.timer_start_eye:  
                    self.timer_start_eye = True
                    self.timer_start_mouth = False
                    Clock.schedule_once(self.activete_config_eye, 4) 
                    front_face(True)
            elif total_fingers == 2:
                if not self.timer_start_mouth: 
                    self.timer_start_mouth = True
                    self.timer_start_eye = False
                    Clock.schedule_once(self.activete_config_mouth, 4)
                    front_face(True)
            
    # logica para configurar los ojos
    def update_eyes(self, frame, results_face_mesh):
        screenWidth, screenHeight= frame.shape[1], frame.shape[0]
        if results_face_mesh.multi_face_landmarks is not None:
            coordinate_right_eye = []
            coordinate_left_eye = []
            for face_landmarks in results_face_mesh.multi_face_landmarks: 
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
            self.total_config_eye.append(total_eye)

            
    # logica para configurar la boca
    def update_mouth(self, frame, results_face_mesh):
        screenWidth, screenHeight = frame.shape[1], frame.shape[0]
        if results_face_mesh.multi_face_landmarks is not None:
            coordinate_yawn = []
            for face_landmarks in results_face_mesh.multi_face_landmarks:
               # for para los puntos de la boca
                for index in index_mouth:
                    x = int(face_landmarks.landmark[index].x * screenWidth)
                    y = int(face_landmarks.landmark[index].y * screenHeight)
                    coordinate_yawn.append([x,y])
                    cv2.circle(frame, (x,y), 2, (100, 100, 100), 1)
                    cv2.circle(frame, (x,y), 1, (128, 0, 250), 1)
            total_yawn = aspect_ratio(coordinate_yawn) 
            self.total_config_mouth.append(total_yawn)
        
   
    # activacion de la opcion 1
    def activete_config_eye(self, dt):
        if self.timer_start_eye:
            eyes_config(True)
            self.finger_activete_one = True
         
    # activacion de la opcion 2
    def activete_config_mouth(self, dt):
        if self.timer_start_mouth:
            mouth_config(True)
            self.finger_activete_two = True
                     
    # logica del frame de kivy
    def _create_texture(self, frame):
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = frame[::-1, :, :]
        if self.texture is None:
            self.texture = self._create_texture_from_frame(frame)
        else:
            self.texture.blit_buffer(frame.flatten(), colorfmt='rgb', bufferfmt='ubyte')
        return self.texture
    
    def _create_texture_from_frame(self, frame):
        from kivy.graphics.texture import Texture
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='rgb')
        texture.blit_buffer(frame.flatten(), colorfmt='rgb', bufferfmt='ubyte')
        return texture
    
    def on_draw(self):
        if self.texture:
            self.video_widget.canvas.clear() 
            with self.video_widget.canvas:
                Color(1, 1, 1, 1)  
                Rectangle(pos=self.video_widget.pos, size=self.video_widget.size, texture=self.texture)

    def stop(self):
        self.capture.release()
        #self.holistic.close()  

    # reset de valores
    def go_reset(self, instance):
        # se resetea los valores
        config = configparser.ConfigParser()
        config.read('home\config\config.ini')

        config['Constants']['mouth_constants'] = '0.60'  
        config['Constants']['eye_constats'] = '0.17' 

        with open('home\config\config.ini', 'w') as configfile:
            config.write(configfile)
        # se confirman cambios
        self.config_eyes_label.text = "Ojo por Default"
        self.config_mouth_label.text = "Boca por Default"
        
    # cancelar
    def go_back(self, instance):
        #from main import VideoWidget
        NewFrame.is_active_new = False
        self.manager.current = 'main'
        config = configparser.ConfigParser()
        config.read('home\config\config.ini')

        config['Constants']['is_active_main'] = 'True'  

        with open('home\config\config.ini', 'w') as configfile:
            config.write(configfile)
        
    # informacion de configuracion
    def go_info(self, instance):
        box = BoxLayout(orientation = 'vertical', padding = 3)
        box.add_widget(Label(text = "Informacion de medidas"))
        box.add_widget(Label(text = "Levante un dedo para configurar los ojos"))
        box.add_widget(Label(text = "Levante dos dedos para configurar la boca"))
        close_button = Button()
        box_button = BoxLayout(padding=30, spacing=10, size_hint=(1, 2)) 
        close_button = Button(text="Cerrar", size_hint=(0.5, 1), font_size='14sp') 
        close_button.bind(on_release=lambda x: self.close_button(popup, "Cerrar"))
        box_button.add_widget(close_button)
        box.add_widget(box_button)
        
        popup = Popup(title="Cerrar", content=box, size_hint=(0.5, 0.5))
        sound_option(True)
        popup.open()
        
    # funcion para determinar nuevos valores y regresar al control principal
    def go_confirmation(self, instance):
        processor_eye = 0
        processor_mouth = 0
        config = configparser.ConfigParser()
        config.read('home\config\config.ini')
        # verifica si ya se actualizo los ojos
        if self.config_eyes_label.text == "Ojos Actualizados":
                self.config_eyes_label.text = "Ojo Configurado"
                processor_eye = CSVProcessor("home\data\documents\config_eye.csv", "home\data\documents\processed_eyes.csv") 
                mean_value_eye = processor_eye.process_data(10) 
                #print("La media despues" ,  mean_value_eye)
                config['Constants']['eye_constats'] = str(mean_value_eye)
        # verifica si ya se actualizo la boca                 
        if self.config_mouth_label.text == "Boca Actualizada":
                self.config_mouth_label.text = "Boca Configurada"
                processor_mouth = CSVProcessor("home\data\documents\config_mouth.csv", "home\data\documents\processed_mouth.csv")     
                mean_value_mouth = processor_mouth.process_data(10) 
                #print("La media despues" ,  mean_value_mouth) 
                mean_value_mouth = mean_value_mouth + 0.20
                config['Constants']['mouth_constants'] = str(mean_value_mouth)
        # actualizar constantes
        with open('home\config\config.ini', 'w') as configfile:
            config.write(configfile)
        if self.config_eyes_label.text == 'Ojo Configurado' or self.config_eyes_label.text == 'Boca Configurada':
            NewFrame.is_active_new = False
            self.manager.current = 'main'
    def close_button(self, popup, action):
        popup.dismiss()
        