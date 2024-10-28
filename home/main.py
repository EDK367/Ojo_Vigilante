# importaciones necesarias para funcionamiento del softaware
import cv2
import mediapipe as mp
import configparser
import time
import threading
from kivy.app import App
from kivy.core.audio import SoundLoader
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.graphics import Color, Rectangle
from kivy.clock import Clock
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.properties import BooleanProperty
from kivy.lang import Builder
from function.function_points import aspect_ratio, average, calculate_distance
from tools.drawing import drawing_line, drawing_triangle
from tools.draw_landmarks import draw_landmarks_holistic, draw_landmarks_face_mesh
from tools.activate_alerts_lvl import activate_alert
from config.config_landmarks import NewFrame

# declaracion de variables de mediapipe
mp_drawing = mp.solutions.drawing_utils # dibujo
mp_drawing_styles = mp.solutions.drawing_styles # dibujo por default
mp_holistic = mp.solutions.holistic # holistic
mp_face_mesh = mp.solutions.face_mesh # face

# funcion encargada de cargar las constantes
def load_constants_from_config(file_path):
    config = configparser.ConfigParser()
    config.read(file_path)
    return config['Constants']

constants = load_constants_from_config("home\config\config.ini")

# declaracion de indices
index_left_eye = [33, 160, 158, 133, 153, 144]
index_right_eye = [362, 385, 387, 263, 373, 380]
index_mouth = [61, 37, 267, 291, 314, 84]
index_shoulder = [11, 12]
index_shoulder_and_nose = [0, 11, 12]

index_point_left_eye = [33]
index_point_right_eye = [263]
index_hand = [10]

IS_ACTIVE_MAIN = (constants['is_active_main'])
# declaracion de control de datos
YAWN_ACTIVETE = float(constants['mouth_constants'])
NUM_FRAME_YAWN = 20

CLOSED_EYE = float(constants['eye_constats'])
NUM_FRAME_CLOSED = 5

DOZING_OFF = 80
NUM_FRAME_DOZZING = 2

RUB_ACTIVATE = 90
NUM_FRAME_RUBS = 10
YAWN_HAND_ACTIVATE = 100

# variables auxilales de control de datos
line_mouth = [] # boca
line_eye = [] # ojos


# clase contenedora de funciones para ejecucion del software
class VideoWidget(Widget):
    # funcion de ejecucion
    def __init__(self, **kwargs):
        self.play_sound("home\sounds\Welcome-Mildred.mp3")
        super(VideoWidget, self).__init__(**kwargs)
        
        self.capture = cv2.VideoCapture(0, cv2.CAP_DSHOW) # captura de camara con cv2
        # declaracion y configuracion de holistic y face_mesh
        self.holistic = mp_holistic.Holistic(static_image_mode = False, 
            model_complexity = 1)
        self.face_mesh = mp_face_mesh.FaceMesh(static_image_mode = False, 
            max_num_faces = 1, 
            refine_landmarks=True, 
            min_detection_confidence=0.7,
            min_tracking_confidence=0.8      
        )
        # configuracion
        self.texture = None # dibujo del frame
        self.frame_count = 0 # control del frame
        self.start_time = 0 # control de tiempo
        # conteo 
        self.long_blinks = 0 # parpadeos largos
        self.short_blinks = 0 # parpadeos cortos
        self.yawns = 0 # bostezos
        self.nodding_off = 0 # cabeceos
        self.rubs = 0 # frotaciones de ojos
        # controlador de conteo
        self.long_blinks_label = Label(text="Parpadeos largos: 0", font_size='15sp', color=(1, 1, 1, 1))
        self.short_blinks_label = Label(text="Parpadeos Cortos: 0", font_size='15sp', color=(1, 1, 1, 1))
        self.yawns_label = Label(text="Bostezos: 0", font_size='15sp', color=(1, 1, 1, 1))
        self.nodding_off_label = Label(text="Cabeceos: 0", font_size='15sp', color=(1, 1, 1, 1))
        self.rubs_label = Label(text="Frotaciones de Ojos: 0", font_size='15sp', color=(1, 1, 1, 1))
        
        # declaración de variables auxiliares como atributos de la clase
        self.aux_counter_mouth = 0
        self.aux_counter_eye = 0
        self.aux_counter_dozzing = 0
        self.aux_counter_rubs = 0
        self.reset = 0
        # declaracion de variables para alertas
        self.alert_active = False
        self.start_time = time.time()
        
        # control de frame
        Clock.schedule_interval(self.update, 1.0 / 30.0)
        
    
        
    # funcion de actualizacion de frame 
    def update(self, dt):  
        # caputra de datos en la camara
        ret, frame = self.capture.read()
        
        # fallo de captura en imagen
        if not ret:
            return

        # control de frame
        frame = cv2.flip(frame, 1) # espejo en horizontal
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) # color
        results_holistic = self.holistic.process(frame_rgb) # cuerpo, cara, manos
        results_face_mesh = self.face_mesh.process(frame_rgb) # cara

        # dibujo de landmarks
        draw_landmarks_holistic(self, frame, results_holistic, mp_drawing, mp_drawing_styles, mp_holistic)
        draw_landmarks_face_mesh(self, frame, results_face_mesh, mp_drawing, mp_face_mesh)
        
        # funciones de conteo
        self.dozing_off_update(frame, results_holistic)
        self.eye_blinks_update(frame, results_face_mesh)
        self.mouth_yawn_update(frame, results_face_mesh)
        # funcion para detectar la frotacion
        self.hand_rubs_update(frame, results_holistic, True, True)
        self.hand_rubs_update(frame, results_holistic, True, False)
        self.hand_rubs_update(frame, results_holistic, False, False)
        self.hand_rubs_update(frame, results_holistic, False, True)
            
        # llamada de alertas
        self.timer()
        
        # conversion del frame a textura
        self.texture = self._create_texture(frame)
        self.on_draw()  # actualizacion con el nuevo frame
        
        self.long_blinks_label.text = f"Parpadeos largos: {(self.long_blinks)}"
        self.short_blinks_label.text = f"Parpadeos Cortos: {(self.short_blinks)}"
        self.yawns_label.text = f"Bostezos: {(self.yawns)}"
        self.nodding_off_label.text = f"Cabeceos: {(self.nodding_off)}"
        self.rubs_label.text = f"Frotaciones de Ojos: {(self.rubs)}"
        self.frame_count += 1
        
        
    # logica para los cabeceos
    def dozing_off_update(self, frame, results_holistic):
        screenWidth, screenHeight= frame.shape[1], frame.shape[0]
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
            coordinate_shoulder_nose = x_shoulder_nose + y_shoulder_nose
            #print(coordinates_points)
            # declaracion de puntos
            point1 = (int(coordinate_shoulder_nose[0]), int(coordinate_shoulder_nose[4])) # nose
            point2 = (int(coordinate_shoulder_nose[1]), int(coordinate_shoulder_nose[5])) # shoulder right
            point3 = (int(coordinate_shoulder_nose[2]), int(coordinate_shoulder_nose[6])) # shoulder left
            point_center = (int(coordinate_shoulder_nose[3]), int(coordinate_shoulder_nose[7])) 
            # shoulder center distance_shoulder_nose = calculate_distance(point1, point_center)
            distance_shoulder_nose = calculate_distance(point1, point_center)
            drawing_triangle(frame, point1, point2, point3, point_center)
            # este if servira para los cabeceos
            if distance_shoulder_nose < DOZING_OFF:
                self.aux_counter_dozzing += 1
            else:
                if self.aux_counter_dozzing >= NUM_FRAME_DOZZING:
                    self.aux_counter_dozzing = 0
                    self.nodding_off += 1
                else: 
                    self.aux_counter_dozzing = 0
    
    # logica para los parpadeos
    def eye_blinks_update(self, frame, results_face_mesh):  
        screenWidth, screenHeight= frame.shape[1], frame.shape[0]
        if results_face_mesh.multi_face_landmarks is not None:
            # variables auxiliares
            coordinate_right_eye = []
            coordinate_left_eye = []
            # for para los puntos de los ojos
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
                    cv2.circle(frame, (x,y), 2, (100, 100, 100), 1)
                    cv2.circle(frame, (x,y), 1, (128, 0, 250), 1)
            left_eye = aspect_ratio(coordinate_left_eye)
            right_eye = aspect_ratio(coordinate_right_eye)
            total_eye = (right_eye + left_eye) / 2
            # if para control de sueño
            if total_eye < CLOSED_EYE:
                self.aux_counter_eye += 1
            else:
                if self.aux_counter_eye >= NUM_FRAME_CLOSED + 25:
                    self.aux_counter_eye = 0
                    self.long_blinks += 1
                elif  self.aux_counter_eye >= NUM_FRAME_CLOSED:
                    self.aux_counter_eye = 0
                    self.short_blinks += 1
                else: 
                    self.aux_counter_eye = 0        
    
    # logica para los bostezos normales
    def mouth_yawn_update(self, frame, results_face_mesh):
        screenWidth, screenHeight = frame.shape[1], frame.shape[0]
        # variables auxiliares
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
            # este if servira para los bostezos
            if total_yawn > YAWN_ACTIVETE:
                    self.aux_counter_mouth += 1
            else:
                if self.aux_counter_mouth >= NUM_FRAME_YAWN:
                    self.aux_counter_mouth = 0
                    self.yawns += 1
                else:
                    self.aux_counter_mouth = 0

    # logica de frotacion de ojo y posibles bostezos
    def hand_rubs_update(self, frame, results_holistic, eye_right, hand_right):
        screenWidth, screenHeight = frame.shape[1], frame.shape[0]
        # variables auxiliares
        RUB_ACTIVATE_TIME = 30
        tmp1=""
        tmp2=""
        if hand_right:
            tmp1 = results_holistic.right_hand_landmarks
        else:
            tmp1 = results_holistic.left_hand_landmarks
        if results_holistic.face_landmarks is not None and tmp1 is not None:
            if eye_right:
                tmp2 = index_right_eye
            else: 
                tmp2 = index_left_eye
            #  obteniendo coordendas del ojo derecho/izquierdo
            for index in tmp2:
                x_eye = int(results_holistic.face_landmarks.landmark[index].x * screenWidth)
                y_eye = int(results_holistic.face_landmarks.landmark[index].y * screenHeight)
            
            # obteniendo coordenadas de la mano derecha/izquierda
            for index in index_hand:
                x_hand = int(tmp1.landmark[index].x * screenWidth)
                y_hand = int(tmp1.landmark[index].y * screenHeight)
            drawing_line((x_eye, y_eye), (x_hand, y_hand),frame)
            distance = calculate_distance((x_eye, y_eye), (x_hand, y_hand))
            if distance < RUB_ACTIVATE:
                self.aux_counter_rubs += 1
            else:
                if self.aux_counter_rubs > NUM_FRAME_RUBS:
                    self.aux_counter_rubs = 0
                    self.rubs += 1
                else:
                    self.aux_counter_rubs = 0
    
    # logica que llama a la activacion de alertas cada 30 segs
    def timer(self):
        if time.time() - self.start_time >= 8:
            print("llega a 8")
            if not self.alert_active:
                self.alerts_controller()
            self.start_time = time.time()
            self.alert_active = False
            self.reset += 1
            
        if self.reset == 4:
            self.reset = 0
            self.deactivate()

    # logica de activacion de las alertas
    def alerts_controller(self):
        if self.short_blinks >= 6 or self.yawns >= 3:
            print("activando alerta 1")
            activate_alert(1)
            self.alert_active = True
            self.deactivate()
        elif self.rubs >= 5 or self.yawns >= 6 or self.nodding_off >= 3:
            print("activando alerta 3")
            activate_alert(3)
            self.alert_active = True
            self.deactivate()
        elif self.rubs >= 3 or self.yawns >= 4:
            print("activando alerta 2")
            activate_alert(2)
            self.alert_active = True
            self.deactivate()
        elif self.nodding_off > 10 or self.long_blinks > 3:
            print("activando alerta 4")
            activate_alert(4)
            self.alert_active = True
            self.deactivate()
    
    # encargado de reproducir el sonido de manera simultanea
    def play_sound(self, sound_file):
        threading.Thread(target=self._play_sound_thread, args=(sound_file,)).start()

    def _play_sound_thread(self, sound_file):       
        sound = SoundLoader.load(sound_file)
        if sound:
            #print("Tiene que sonar")
            sound.play()
      
    # logica para el reseteo de valores
    def deactivate(self):
        self.long_blinks = 0
        self.short_blinks = 0
        self.yawns = 0
        self.nodding_off = 0
        self.rubs = 0
        # Actualizar las etiquetas
        self.long_blinks_label.text = "Parpadeos largos: 0"
        self.short_blinks_label.text = "Parpadeos Cortos: 0"
        self.yawns_label.text = "Bostezos: 0"
        self.nodding_off_label.text = "Cabeceos: 0"
        self.rubs_label.text = "Frotaciones de Ojos: 0"       
    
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
            self.canvas.clear()
            with self.canvas:
                Color(1, 1, 1, 1)
                Rectangle(pos=self.pos, size=self.size, texture=self.texture)

    def stop(self):
        self.capture.release()
        #self.holistic.close()

# creacion de la app 
class MainApp(App):
    def build(self):
        print("cargando archivo de estilo")
        Builder.load_file('config_style_main.kv')
        # contenedor
        self.title = "Ojo Vigilante"
        self.icon = "home\images\logo.png"
        
        screen_manager = ScreenManager()
        main_screen = Screen(name = 'main')
        layout = BoxLayout(orientation = 'vertical')
        self.video_widget = VideoWidget()
        # declaracion y uso de los layout
        counter_layout = GridLayout(cols=3, size_hint=(1, 0.15))
        counter_layout.add_widget(self.video_widget.long_blinks_label)
        counter_layout.add_widget(self.video_widget.short_blinks_label)
        counter_layout.add_widget(self.video_widget.yawns_label)
        counter_layout.add_widget(self.video_widget.nodding_off_label)
        counter_layout.add_widget(self.video_widget.rubs_label)
        settings_landmarks = Button(text="Ajustes") 
        settings_landmarks.bind(on_release = self.show_confirmation_popup)
        counter_layout.add_widget(settings_landmarks)
        
        layout.add_widget(counter_layout)
        layout.add_widget(self.video_widget)
        
        main_screen.add_widget(layout)
        screen_manager.add_widget(main_screen)
        
        settings_screen = NewFrame(name = 'landmarks_config')
        screen_manager.add_widget(settings_screen)
        
        # guarda el screenManager en el programa
        self.screen_manager = screen_manager 
        return screen_manager
    
    # componente de kivy para realizar la configuracion
    def show_confirmation_popup(self, instance):
        box = BoxLayout(orientation = 'vertical', padding = 5)
        box.add_widget(Label(text="¿Desea Personalizar los Landmarks?"))

        btn_box = BoxLayout(padding=5, spacing=10, size_hint=(1, 0.3)) 
        btn_yes = Button(text="Si", size_hint=(0.5, 1), font_size='14sp')  
        btn_no = Button(text="No", size_hint=(0.5, 1), font_size='14sp')  

        btn_yes.bind(on_release=lambda x: self.confirm_action(popup, "Si"))
        btn_no.bind(on_release=lambda x: self.confirm_action(popup, "No"))

        btn_box.add_widget(btn_no)
        btn_box.add_widget(btn_yes)
        box.add_widget(btn_box)
        
        popup = Popup(title='Confirmación', content=box, size_hint=(0.5, 0.5))
        popup.open()

    # componente de kivy para realizar la accion
    def confirm_action(self, popup, action):
        if action == "Si":
            self.screen_manager.current = 'landmarks_config'
            NewFrame.is_active_new = True
            NewFrame.is_active_sound = True
            popup.dismiss()
        else: 
            popup.dismiss()
    
            
    def on_stop(self):
        self.video_widget.stop()

# main para correr la app
if __name__ == '__main__':
    MainApp().run()
   