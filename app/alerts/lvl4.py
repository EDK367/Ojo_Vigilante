import pygame as pg

from app.alerts.lvl3 import alert_lvl_three # importando libreria para reproducir archivos de audio

def alert_lvl_four(active):
    if active:
        #activando alerta de nivel 3
        alert_lvl_three(active)
        
        #mandar ubicacion a numero prestablecido