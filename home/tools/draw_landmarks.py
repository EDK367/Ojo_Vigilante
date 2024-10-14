# clase contenedor para dibujar los landmark
import cv2
import mediapipe as mp
from kivy.app import App
from kivy.graphics import Color, Rectangle
from kivy.clock import Clock
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout

# funcion para dibujar holistic
def draw_landmarks_holistic(self, frame, results_holistic, mp_drawing, mp_holistic):
    # obtencion del tamaño
    screenWidth, screenHeight, _ = frame.shape
    # rostro
    if results_holistic.face_landmarks:
        mp_drawing.draw_landmarks(
            frame, results_holistic.face_landmarks, mp_holistic.FACEMESH_TESSELATION,
            mp_drawing.DrawingSpec(color = (255, 255, 0), thickness = 1, circle_radius = 1),
            mp_drawing.DrawingSpec(color = (255, 0, 0), thickness = 1)
        )  
    # mano izquierda
    if results_holistic.left_hand_landmarks:
        mp_drawing.draw_landmarks(
            frame, results_holistic.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
            mp_drawing.DrawingSpec(color = (255, 255, 0), thickness = 2, circle_radius = 1),
            mp_drawing.DrawingSpec(color = (255, 0, 0), thickness = 2)
        )
    # mano derecha
    if results_holistic.right_hand_landmarks:
        mp_drawing.draw_landmarks(
            frame, results_holistic.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
            mp_drawing.DrawingSpec(color = (0, 255, 0), thickness = 2, circle_radius = 1),
            mp_drawing.DrawingSpec(color = (57, 143, 0), thickness = 2)
        )
    # postura
    if results_holistic.pose_landmarks:
        mp_drawing.draw_landmarks(
            frame, results_holistic.pose_landmarks, mp_holistic.POSE_CONNECTIONS,
            mp_drawing.DrawingSpec(color = (203, 192, 255), thickness = 2, circle_radius = 1),
            mp_drawing.DrawingSpec(color = (203, 192, 255), thickness = 2)
        )

# funcion para dibujar face mesh
def draw_landmarks_face_mesh(self, frame, results_face_mesh, mp_drawing, mp_face_mesh):
    if results_face_mesh.multi_face_landmarks is not None:
        for face_landmarks in results_face_mesh.multi_face_landmarks:
            mp_drawing.draw_landmarks(frame, face_landmarks,
                mp_face_mesh.FACEMESH_CONTOURS,
                mp_drawing.DrawingSpec(color = (0, 128, 0), thickness = 1, circle_radius = 1), # landmarks
                mp_drawing.DrawingSpec(color = (255, 255, 255), thickness = 1)) # circle