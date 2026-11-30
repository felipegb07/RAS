import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/ras220/Escritorio/ROS1J/Ras_Hovercraft/ras_Hovercraft_ws/install/hovercraft_code'
