// ROS 2 -> ESP32 over WiFi: "1" turns the LED on, anything else turns it off.
// Use it with: ros2 run arduinobot_firmware wifi_transmitter --ros-args -p host:=<ESP32 IP>
#include <Arduino.h>
#include <ESP32Servo.h>
#include <WiFi.h>

const char* ssid = "A37 de Sergio";          // <-- change: your WiFi network
const char* password = "chastiny";  // <-- change: its password
const int serverPort = 8080;
const int trigPin = 9;
const int echoPin = 10;
const int servoPin = 6;

WiFiServer server(serverPort);    // the ESP32 waits for ROS 2 on port 8080
WiFiClient client;                // the connection with the ROS 2 node

const int LED_PIN = 32;            // on-board LED of most ESP32 DevKit boards

long medirDistanciaCm() {
  // Asegura pulso limpio en TRIG
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);

  // Envía pulso ultrasónico de 10 microsegundos
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  // Mide la duración del eco en microsegundos (timeout de 30 ms ~ 5 m)
  long duracion = pulseIn(echoPin, HIGH, 30000);
  if (duracion == 0) {
    return -1; // Sin lectura válida dentro del rango
  }

  // Velocidad del sonido ~0.0343 cm/us (ida y vuelta -> dividir entre 2)
  long distancia = (duracion * 0.0343) / 2;
  return distancia;
}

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

    pinMode(trigPin, OUTPUT);
    pinMode(echoPin, INPUT);

    miServo.attach(servoPin);
    miServo.write(90);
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
        long distancia = medirDistanciaCm();
        if (50 < distancia){
            // Map the angle to the servo position
            int servoPosition = map(Angulo, 0, 180, 0, 180);
            // Move the servo to the desired position
            myServo.write(servoPosition);
        }
        else {
            // If the distance is less than or equal to 50 cm, stop the servo
            myServo.write(0); // Move the servo to a neutral position (90 degrees)
        }
    }
    delay(10);
}