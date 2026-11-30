import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/felipe/Proyecto_HC/RAS/Ras_Hovercraft/ras_Hovercraft_ws/src/hovercraft_code/install/hovercraft_code'
