import cv2
import mediapipe as mp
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
from kivy.graphics.texture import Texture

# declaracion de variables de mediapipe
mp_drawing = mp.solutions.drawing_utils # dibujo
mp_drawing_styles = mp.solutions.drawing_styles # dibujo por default
mp_holistic = mp.solutions.holistic # holistic
mp_face_mesh = mp.solutions.face_mesh # face

# clase para NewFrame
class NewFrame(Screen):
    # funcion de ejecucion
    def __init__(self, **kwargs):
        super(NewFrame, self).__init__(**kwargs)
        self.capture = cv2.VideoCapture(0, cv2.CAP_DSHOW) # captura de camara con cv2 
        # declaracion y configuracion de holistic y face_mesh (holistic por si sirve a futuro)
        self.holistic = mp_holistic.Holistic(static_image_mode=False, model_complexity=1)
        self.face_mesh = mp_face_mesh.FaceMesh(static_image_mode=False, 
            max_num_faces=1, 
            refine_landmarks=True, 
            min_detection_confidence=0.7,
            min_tracking_confidence=0.8)
        # variables
        self.eyes = 0
        self.mouth = 0
        # declaracion del layout
        layout = BoxLayout(orientation='vertical')
        # declaramos camara y la metemos en el layout
        self.video_widget = BoxLayout()
        layout.add_widget(self.video_widget)
        # declaramos un GridLayout para la informacion y los botones
        config_layout = GridLayout(cols=6, size_hint=(1, 0.2))
        self.config_eyes = Label(text="Ojos: 0", font_size='15sp', color=(1, 1, 1, 1))
        self.config_mouth = Label(text="Boca: 0", font_size='15sp', color=(1, 1, 1, 1))
        back_button = Button(text="Cancelar", size_hint=(0.3, 0.3), size=(100, 50))
        info_button = Button(text="Informacion", size_hint=(0.3, 0.3), size=(25, 25))
        confirm_button = Button(text="Confirmar", size_hint=(0.3, 0.3), size=(10, 10))
        back_button.bind(on_release=self.go_back)
        info_button.bind(on_release=self.go_info)
        config_layout.add_widget(back_button)
        config_layout.add_widget(self.config_eyes)
        config_layout.add_widget(self.config_mouth)
        config_layout.add_widget(info_button)
        config_layout.add_widget(confirm_button)

        self.texture = None  
        self.frame_count = 0  
        layout.add_widget(config_layout)
        self.add_widget(layout)  
        Clock.schedule_interval(self.update, 1.0 / 60.0)

          
    
    def update(self, dt):
        ret, frame = self.capture.read()
        if not ret:
            return
        
        frame = cv2.flip(frame, 1)  
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  
        results_holistic = self.holistic.process(frame_rgb)  
        results_face_mesh = self.face_mesh.process(frame_rgb)  
        
        self.texture = self._create_texture(frame)
        self.on_draw() 
        self.frame_count += 1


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
        self.holistic.close()  

    # funciones de los botones
    # cancelar
    def go_back(self, instance):
        self.manager.current = 'main'  
    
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
        popup.open()
        
    def close_button(self, popup, action):
        popup.dismiss()