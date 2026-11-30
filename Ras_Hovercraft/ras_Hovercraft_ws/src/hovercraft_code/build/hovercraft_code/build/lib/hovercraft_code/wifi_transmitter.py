import socket                  # TCP/IP over WiFi

import rclpy
from rclpy.executors import ExternalShutdownException
from std_msgs.msg import String

node = None
esp32 = None


def msg_callback(msg):
    # Every message on /wifi/transmitter is sent to the ESP32, ending with a new line
    global node, esp32
    node.get_logger().info(f'Sending to ESP32: {msg.data}')
    esp32.sendall((msg.data + '\n').encode('utf-8'))   # the ESP32 reads until '\n'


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
    node.declare_parameter('host', '2.20.176.47')
    node.declare_parameter('port', 8080)
    esp32 = connect_to_esp32()
    node.create_subscription(String, 'wifi/transmitter', msg_callback, 10)

    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass

    esp32.close()
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()