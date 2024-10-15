# importando libreria para reproducir archivos de audio
import pygame as pg

# ubicacion del audio de la alerta
alert_sound = "//sounds"

def alert_lvl_two(active):
    if active:
        try:
            pg.mixer.music.load(alert_sound)
            pg.mixer.music.set_volume(1)
            pg.mixer.music.play()
            
        except Exception as e:
            print("404 - No se encontro el audio")
        
        #activar vibracion del celular
