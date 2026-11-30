// ROS 2 -> ESP32 over WiFi: "1" turns the LED on, anything else turns it off.
// Use it with: ros2 run arduinobot_firmware wifi_transmitter --ros-args -p host:=<ESP32 IP>
#include <Arduino.h>
#include <ESP32Servo.h>
#include <WiFi.h>

const char* ssid = "A37 de Sergio";          // <-- change: your WiFi network
const char* password = "chastiny";  // <-- change: its password
const int serverPort = 8080;

WiFiServer server(serverPort);    // the ESP32 waits for ROS 2 on port 8080
WiFiClient client;                // the connection with the ROS 2 node

const int LED_PIN = 32;            // on-board LED of most ESP32 DevKit boards

void connectWiFi() {
    WiFi.begin(ssid, password);
    Serial.print("Connecting to WiFi");
    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
    }
    Serial.println("\nWiFi connected");
    Serial.print("IP Address: ");
    Serial.println(WiFi.localIP());   // <-- write this IP in the ROS 2 node (-p host:=...)
    server.begin();
    Serial.println("Server started");
}

void setup() {
    Serial.begin(115200);
    pinMode(LED_PIN, OUTPUT);
    connectWiFi();
}

void loop() {
    if (!client.connected()) {               // nobody connected yet?
        client = server.available();         // accept a new connection
        if (client) {
            Serial.println("Client connected");
        }
    }

    if (client && client.available()) {      // data waiting?
        int data = client.readStringUntil('\n').toInt();
        Serial.print("Received: ");
        Serial.println(data);
        data.trim();  // remove whitespace
        // 130, ON 
        Angulo,State=data.split(','); // split the data into angle and state
        if (State == 'ON') {
            digitalWrite(LED_PIN, HIGH);
        } else {
            digitalWrite(LED_PIN, LOW);
        }
        if(Angulo >= 0 && Angulo <= 180) {
            // Map the angle to the servo position
            int servoPosition = map(Angulo, 0, 180, 0, 180);
            // Move the servo to the desired position
            myServo.write(servoPosition);
        }
    }
    delay(10);
}