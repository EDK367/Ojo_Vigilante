import numpy as np
import cv2
import mediapipe as mp
from kivy.app import App
from kivy.graphics import Color, Rectangle
from kivy.clock import Clock
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout

mp_drawing = mp.solutions.drawing_utils
mp_holistic = mp.solutions.holistic

class VideoWidget(Widget):
    def __init__(self, **kwargs):
        super(VideoWidget, self).__init__(**kwargs)
        self.capture = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        self.holistic = mp_holistic.Holistic(static_image_mode=False, model_complexity=1)
        self.texture = None
        self.x_points_eye = []
        self.y_points_eye = []
        self.frame_count = 0

        # Contadores para diferentes partes (ejemplo ojos, manos)
        self.eye_point_count_label = Label(text="Eye points: 0", font_size='20sp', color=(1, 1, 1, 1))
        self.hand_left_count_label = Label(text="Left hand points: 0", font_size='20sp', color=(1, 1, 1, 1))
        self.hand_right_count_label = Label(text="Right hand points: 0", font_size='20sp', color=(1, 1, 1, 1))

        Clock.schedule_interval(self.update, 1.0 / 30.0)  # Update at 30 FPS

    def update(self, dt):
        ret, frame = self.capture.read()
        if not ret:
            print("Failed to capture image")
            return

        frame = cv2.flip(frame, 1)
        frame = cv2.flip(frame, 0)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.holistic.process(frame_rgb)

        # Dibujar los puntos clave
        self.draw_landmarks(frame, results)

        # Convertir frame a textura
        self.texture = self._create_texture(frame)
        self.on_draw()  # Actualizar el canvas con el nuevo frame

        # Actualizar los contadores
        self.eye_point_count_label.text = f"Eye points: {len(self.x_points_eye)}"
        if results.left_hand_landmarks:
            self.hand_left_count_label.text = f"Left hand points: {len(results.left_hand_landmarks.landmark)}"
        if results.right_hand_landmarks:
            self.hand_right_count_label.text = f"Right hand points: {len(results.right_hand_landmarks.landmark)}"
        
        self.frame_count += 1

    def draw_landmarks(self, frame, results):
        h, w, _ = frame.shape

        # Dibujar manos si hay puntos clave
        if results.left_hand_landmarks:
            mp_drawing.draw_landmarks(
                frame, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(255, 255, 0), thickness=2, circle_radius=1),
                mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
            )

        if results.right_hand_landmarks:
            mp_drawing.draw_landmarks(
                frame, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(255, 255, 0), thickness=2, circle_radius=1),
                mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
            )

        # Dibujar puntos de la cara si existen
        if results.face_landmarks:
            mp_drawing.draw_landmarks(
                frame, results.face_landmarks, mp_holistic.FACEMESH_TESSELATION,
                mp_drawing.DrawingSpec(color=(255, 255, 0), thickness=1, circle_radius=1),
                mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=1)
            )

        # Capturar puntos clave del ojo
        if results.face_landmarks is not None:
            for index in [362]:  # Punto del ojo derecho
                x = int(results.face_landmarks.landmark[index].x * w)
                y = int(results.face_landmarks.landmark[index].y * h)
                self.x_points_eye.append(x)
                self.y_points_eye.append(y)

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

class MainApp(App):
    def build(self):
        layout = BoxLayout(orientation='vertical')
        self.video_widget = VideoWidget()

        # Layout para los contadores en un espacio organizado
        counter_layout = GridLayout(cols=3, size_hint=(1, 0.2))
        counter_layout.add_widget(self.video_widget.eye_point_count_label)
        counter_layout.add_widget(self.video_widget.hand_left_count_label)
        counter_layout.add_widget(self.video_widget.hand_right_count_label)

        layout.add_widget(counter_layout)  # Los contadores en la parte superior
        layout.add_widget(self.video_widget)  # El feed de video

        return layout

    def on_stop(self):
        self.video_widget.stop()

if __name__ == '__main__':
    MainApp().run()
