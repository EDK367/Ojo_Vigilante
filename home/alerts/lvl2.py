import pygame as pg
import os
import time

pg.mixer.init()

alert_sound = r"sounds\sounds_alert_sound.mp3"

def alert_lvl_two(active):
    if active:
        if os.path.exists(alert_sound):  
            try:
                pg.mixer.music.load(alert_sound)
                pg.mixer.music.set_volume(1)  
                pg.mixer.music.play()
                print("Reproduciendo audio...")

                while pg.mixer.music.get_busy(): 
                    time.sleep(1)

            except Exception as e:
                print(f"Error al reproducir el sonido: {e}")
        # activar vibracion de celular
        
alert_lvl_two(True)
