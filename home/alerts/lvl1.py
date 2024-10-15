# importando libreria para reproducir archivos de audio
import pygame as pg
import os

#ubicacion del audio de la alerta
alert_sound =  os.path.join("sounds", "alert_sound.mp3")

def alert_lvl_one(active):
    if active:
        try:
            pg.mixer.music.load(alert_sound) #cargando el archivo de audio
            pg.mixer.music.set_volume(0.4) #colocando el nivel del audio al 40% 
            pg.mixer.music.play()#reproduciendo el archivo de audio
            
        except Exception as e:
            print("404 - No se encontro el audio")
            