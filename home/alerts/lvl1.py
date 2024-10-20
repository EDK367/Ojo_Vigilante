# importando libreria para reproducir archivos de audio
import pygame as pg
import os
import time

# ubicacion del audio de la alerta
alert_sound =  r"sounds\sounds_alert_sound.mp3"

def alert_lvl_one(active):
    if active:
       if os.path.exists(alert_sound):
            try:
                pg.mixer.music.load(alert_sound) # cargando el archivo de audio
                pg.mixer.music.set_volume(0.6) # colocando el nivel del audio al 40% 
                pg.mixer.music.play() # reproduciendo el archivo de audio
                print("reproduciendo audio")

                while pg.mixer.music.get_busy():
                    time.sleep(1)
                             
            except Exception as e:
                print(f"Error al reproducir el sonido: {e}")
            