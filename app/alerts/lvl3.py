import pygame as pg

from app.alerts.lvl2 import alert_lvl_two # importando libreria para reproducir archivos de audio

def alert_lvl_three(active):
    if active:
        #activando alerta de nivel 2
        alert_lvl_two(active)   
         
        #realizar la llamada a numero prestablecido
    
    