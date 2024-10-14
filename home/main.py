# importaciones necesarias para funcionamiento del softaware
import cv2
import mediapipe as mp
from kivy.app import App
from kivy.graphics import Color, Rectangle
from kivy.clock import Clock
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from function.function_points import aspect_ratio, average, calculate_distance
from tools.drawing import drawing_line, drawing_triangle
from tools.draw_landmarks import draw_landmarks_holistic, draw_landmarks_face_mesh

# declaracion de variables de mediapipe
mp_drawing = mp.solutions.drawing_utils # dibujo
mp_holistic = mp.solutions.holistic # holistic
mp_face_mesh = mp.solutions.face_mesh # face

# declaracion de indices
index_left_eye = [33, 160, 158, 133, 153, 144]
index_right_eye = [362, 385, 387, 263, 373, 380]
index_mouth = [61, 37, 267, 291, 314, 84]
index_shoulder = [11, 12]
index_shoulder_and_nose = [0, 11, 12]

# declaracion de control de datos
YAWN_ACTIVETE = 0.60
NUM_FRAME_YAWN = 30

CLOSED_EYE = 0.20
NUM_FRAME_CLOSED = 5

DOZING_OFF = 60
NUM_FRAME_DOZZING = 2

# variables auxilales de control de datos
line_mouth = [] # boca
line_eye = [] # ojos

# clase contenedora de funciones para ejecucion del software
class VideoWidget(Widget):
    # funcion de ejecucion
    def __init__(self, **kwargs):
        super(VideoWidget, self).__init__(**kwargs)
        self.capture = cv2.VideoCapture(0, cv2.CAP_DSHOW) # captura de camara con cv2
        # declaracion y configuracion de holistic y face_mesh
        self.holistic = mp_holistic.Holistic(static_image_mode = False, 
            model_complexity = 1)
        self.face_mesh = mp_face_mesh.FaceMesh(static_image_mode = False, 
            max_num_faces = 1, 
            refine_landmarks=True, 
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5      
        )
        self.texture = None # dibujo del frame
        self.frame_count = 0 # control del frame
        # conteo 
        self.long_blinks = 0 # parpadeos largos
        self.short_blinks = 0 # parpadeos cortos
        self.yawns = 0 # bostezos
        self.nodding_off = 0 # cabeceos
        self.rubs = 0 # frotaciones de ojos
        # controlador de conteo
        self.long_blinks_label = Label(text="Parpadeos largos: 0", font_size='10sp', color=(1, 1, 1, 1))
        self.short_blinks_label = Label(text="Parpadeos Cortos: 0", font_size='10sp', color=(1, 1, 1, 1))
        self.yawns_label = Label(text="Bostezos: 0", font_size='10sp', color=(1, 1, 1, 1))
        self.nodding_off_label = Label(text="Cabeceos: 0", font_size='10sp', color=(1, 1, 1, 1))
        self.rubs_label = Label(text="Frotaciones de Ojos: 0", font_size='10sp', color=(1, 1, 1, 1))
        
        # declaración de variables auxiliares como atributos de la clase
        self.aux_counter_mouth = 0
        self.aux_counter_eye = 0
        self.aux_counter_dozzing = 0
        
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
        frame = cv2.flip(frame, 0) # espejo en vertical
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) # color
        results_holistic = self.holistic.process(frame_rgb) # cuerpo, cara, manos
        results_face_mesh = self.face_mesh.process(frame_rgb) # cara

        # dibujo de landmarks
        draw_landmarks_holistic(self, frame, results_holistic, mp_drawing, mp_holistic)
        draw_landmarks_face_mesh(self, frame, results_face_mesh, mp_drawing, mp_face_mesh)
        self.dozing_off_update(frame, results_holistic)
        self.yawn_update(frame, results_face_mesh)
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
            point_center = (int(coordinate_shoulder_nose[3]), int(coordinate_shoulder_nose[7])) # shoulder center                distance_shoulder_nose = calculate_distance(point1, point_center)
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
    
    # logica para los bostezos normales
    def yawn_update(self, frame, results_face_mesh):
        screenWidth, screenHeight= frame.shape[1], frame.shape[0]
        # variables auxiliares
        if results_face_mesh.multi_face_landmarks is not None:
            cordinate_yawn = []
            for face_landmarks in results_face_mesh.multi_face_landmarks:
                mp_drawing.draw_landmarks(frame, face_landmarks,
                    mp_face_mesh.FACEMESH_CONTOURS,
                    mp_drawing.DrawingSpec(color = (0, 128, 0), thickness = 1, circle_radius = 1), # landmarks
                    mp_drawing.DrawingSpec(color = (255, 255, 255), thickness = 1) # circle
                ) 
            for face_landmarks in results_face_mesh.multi_face_landmarks:
                for index in index_mouth:
                    x = int(face_landmarks.landmark[index].x * screenWidth)
                    y = int(face_landmarks.landmark[index].y * screenHeight)
                    cordinate_yawn.append([x,y])
                    cv2.circle(frame, (x, y), 2, (255, 0, 255), 1)
            total_yawn = aspect_ratio(cordinate_yawn)
            # este if servira para los bostezos
            if total_yawn > YAWN_ACTIVETE:
                    self.aux_counter_mouth += 1
            else:
                if self.aux_counter_mouth >= NUM_FRAME_YAWN:
                    self.aux_counter_mouth = 0
                    self.yawns += 1
                else:
                    self.aux_counter_mouth = 0

    # logica del frame de kivy
    def _create_texture(self, frame):
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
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
        self.holistic.close()

# creacion de la app 
class MainApp(App):
    def build(self):
        # contenedor
        self.title = "Ojo Vigilante"
        self.icon = "home\images\logo.jpeg"
        layout = BoxLayout(orientation = 'vertical')
        self.video_widget = VideoWidget()
        # declaracion y uso de los layout
        counter_layout = GridLayout(cols=3, size_hint=(1, 0.15))
        counter_layout.add_widget(self.video_widget.long_blinks_label)
        counter_layout.add_widget(self.video_widget.short_blinks_label)
        counter_layout.add_widget(self.video_widget.yawns_label)
        counter_layout.add_widget(self.video_widget.nodding_off_label)
        counter_layout.add_widget(self.video_widget.rubs_label)
        
        layout.add_widget(counter_layout)
        layout.add_widget(self.video_widget)
        return layout
    
    def on_stop(self):
        self.video_widget.stop()

# main para correr la app
if __name__ == '__main__':
    MainApp().run()