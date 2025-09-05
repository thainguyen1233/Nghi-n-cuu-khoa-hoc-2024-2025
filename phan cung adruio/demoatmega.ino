// SKETCH CHO ATMEGA328P (NẠP VÀO PHẦN UNO)
#include <Servo.h>

Servo servo1;
Servo servo2;
Servo servo3;


// Chân của ATmega328P nối với servo
const int SERVO1 = A5;
const int SERVO2 = 9;
const int SERVO3 = 10;

void setup() {
  Serial.begin(115200); // Serial để giao tiếp với ESP8266 (và debug ATmega qua USB khi DIP ở Mode 1)
  Serial.println("[ATmega328P] Khoi dong, san sang nhan lenh...");

  pinMode(SERVO1,OUTPUT);
  servo1.attach(SERVO1);
  servo2.attach(SERVO2);
  servo3.attach(SERVO3);

  // Vị trí ban đầu
  servo1.write(50);
  servo2.write(90);
  servo3.write(30);
  delay(500);
  Serial.println("[ATmega328P] Servo da o vi tri ban dau.");
  Serial.println("-----------------------------------");
}

void loop() {
  if (Serial.available() > 0) {
    String commandFromEsp = Serial.readStringUntil('\n');
    commandFromEsp.trim();
    Serial.print("[ATmega328P] Nhan lenh tu ESP8266: ");
    Serial.println(commandFromEsp);

    if (commandFromEsp.startsWith("COLOR:")) {
      String color = commandFromEsp.substring(6); // Lấy phần màu sau "COLOR:"
      Serial.println("[ATmega328P] Phat hien mau: " + color);
      // Ở đây bạn có thể thêm logic để chỉ gắp một số màu nhất định
      // Ví dụ: if (color == "BLUE" || color == "RED") { grabBox(); }
      grabBox(color); // Gọi hàm gắp hộp, có thể truyền màu nếu cần xử lý khác nhau
    }
  }
}

void grabBox(String detectedColor) {
  Serial.println("[ATmega328P] Thuc hien gap hop cho mau: " + detectedColor);

  servo3.write(40);
  delay(100);

  servo2.write(120);
  delay(100);

  servo1.write(70);
  delay(100);

  for (int angle = 120; angle >= 80; angle--) {
    servo2.write(angle);
    delay(50);
  }
  delay(500);

  for (int angle = 30; angle <= 130; angle++) {
    servo1.write(angle);
    delay(50);
  }
  delay(500); 
  
  for (int angle = 40; angle <= 70; angle++) {
    servo3.write(angle);
    delay(100);
  }
  delay(500);

  for (int angle = 130; angle >= 40; angle--) {
    servo1.write(angle);
    delay(50);
  }
  delay(500); 

  for (int angle = 80; angle <= 120; angle++) {
    servo2.write(angle);
    delay(50);
  }
  delay(500);


  Serial.println("[ATmega328P] Gap hop hoan tat cho mau: " + detectedColor);
  Serial.println("-----------------------------------");
}