# imports de alertas
from alerts.lvl1 import alert_lvl_one
from alerts.lvl2 import alert_lvl_two
from alerts.lvl3 import alert_lvl_three
from alerts.lvl4 import alert_lvl_four
# funcion que decide que alerta se activa
def activate_alert (level):
    print("activando alerta nivel: ", level)
    if level == 1:
        alert_lvl_one(True)
    elif level == 2:
        alert_lvl_two(True)
    elif level == 3:
        alert_lvl_three(True)
    elif level == 4:
        alert_lvl_four(True)
