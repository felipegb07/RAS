import socket
from pynput import keyboard

import rclpy
from rclpy.executors import ExternalShutdownException
from std_msgs.msg import String

node = None
esp32 = None
space_pressed = False          # Estado de la barra espaciadora
a_pressed = False              # Estado de la tecla 'A' (disminuir ángulo)
d_pressed = False              # Estado de la tecla 'D' (aumentar ángulo)
Angulo = 90                    # Ángulo del servomotor entre 0 y 180
step_angle = 5                 # Grados que cambia por cada ciclo del timer (0.1 s)
last_message = None            # Evita envíos repetidos si no cambia el mens                              

def _is_key_a(key):
    return hasattr(key, 'char') and key.char is not None and key.char.lower() == 'a'


def _is_key_d(key):
    return hasattr(key, 'char') and key.char is not None and key.char.lower() == 'd'


def on_press(key):
    global space_pressed, a_pressed, d_pressed
    if key == keyboard.Key.space:
        space_pressed = True
    elif _is_key_a(key):
        a_pressed = True
    elif _is_key_d(key):
        d_pressed = True


def on_release(key):
    global space_pressed, a_pressed, d_pressed
    if key == keyboard.Key.space:
        space_pressed = False
    elif _is_key_a(key):
        a_pressed = False
    elif _is_key_d(key):
        d_pressed = False


def msg_callback(msg):
    # Construye el mensaje con formato "<Angulo>,<ON|OFF>" según el estado actual
    global node, esp32, space_pressed, Angulo, last_message

    estado = 'OFF' if space_pressed else 'ON'
    msg.data = f'{Angulo},{estado}'

    # Envía solo cuando cambia el mensaje (quita este 'if' si deseas envío continuo)
    if msg.data != last_message:
        last_message = msg.data
        node.get_logger().info(f'Sending to ESP32: {msg.data}')
        esp32.sendall((msg.data + '\n').encode('utf-8'))   # the ESP32 reads until '\n'


def timer_callback():
    # Actualiza el ángulo del servo con A/D dentro de [0, 180] y ejecuta msg_callback
    global Angulo, a_pressed, d_pressed, step_angle

    if a_pressed and not d_pressed:
        Angulo = max(0, Angulo - step_angle)
    elif d_pressed and not a_pressed:
        Angulo = min(180, Angulo + step_angle)

    msg = String()
    msg_callback(msg)


def connect_to_esp32():
    global node
    host = node.get_parameter('host').value   # IP printed by the ESP32 in the Serial Monitor
    port = node.get_parameter('port').value
    connection = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    connection.connect((host, port))
    node.get_logger().info(f'Connected to the ESP32 at {host}:{port}')
    return connection


def main():
    global node, esp32
    rclpy.init()
    node = rclpy.create_node('wifi_transmitter')
    node.declare_parameter('host', '172.20.176.47')
    node.declare_parameter('port', 8080)
    esp32 = connect_to_esp32()

    # Inicia el listener de teclado en segundo plano
    listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    listener.start()

    # Mantiene la suscripción si también deseas inyectar mensajes externos
    node.create_subscription(String, 'wifi/transmitter', msg_callback, 10)

    # Actualiza ángulo y estado cada 0.1 s (10 Hz)
    node.create_timer(0.1, timer_callback)

    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass

    listener.stop()
    esp32.close()
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()