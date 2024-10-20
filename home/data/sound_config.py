# importando libreria para reproducir archivos de audio
import pygame as pg
import os
import time

# ESTA CLASE ESTA DESTINA A REPRODUCIR EL SONIDO EN config_landmarks
# sonido de bienvenida a configuracion
def sound_config_welcome(active):
    if active:
        sound = pg.mixer.Sound("home\sounds\config-Mildred.mp3")
        sound.play()
# sonido para indicar que no se ha detectado la cara
def face_no_detected(active):
    if active:
        sound = pg.mixer.Sound("home\sounds\detected-Mildred.mp3")
        sound.play()
# sonido explicando la opcion 1 y la opcion 2
def sound_option(active):
    if active:
        sound = pg.mixer.Sound("home\sounds\config-eye-mouth-Mildred.mp3")
        sound.play()
# sonido de que mire de frente   
def front_face(active):
    if active:
        if not pg.mixer.get_busy():
            sound = pg.mixer.Sound("home\sounds\please-Mildred.mp3")
            sound.play()
# sonido de configuracion de ojos
def eyes_config(active):
    if active:
        if not pg.mixer.get_busy():
            sound = pg.mixer.Sound("home\sounds\close-eye-Mildred.mp3")
            sound.play()
# sonido de configuracion de la boca           
def mouth_config(active):
    if active:
        if not pg.mixer.get_busy():
            sound = pg.mixer.Sound("home\sounds\config-mouth-phrase-Mildred.mp3")
            sound.play()
# sonido de data actualizado 
def analyzed_data(active):
    if active:
        if not pg.mixer.get_busy():
            sound = pg.mixer.Sound("home\sounds\data-mildred.mp3")
            sound.play()