// SKETCH CHO ATMEGA328P (NẠP VÀO PHẦN UNO)
#include <Servo.h>

Servo servo1;
Servo servo2;
Servo servo3;
Servo servo4; // Nếu bạn có 4 servo

// Chân của ATmega328P nối với servo
const int SERVO1_PIN_ATMEGA = 3;
const int SERVO2_PIN_ATMEGA = 5;
const int SERVO3_PIN_ATMEGA = 6;
const int SERVO4_PIN_ATMEGA = 9; // Ví dụ

void setup() {
  Serial.begin(115200); // Serial để giao tiếp với ESP8266 (và debug ATmega qua USB khi DIP ở Mode 1)
  Serial.println("[ATmega328P] Khoi dong, san sang nhan lenh...");

  servo1.attach(SERVO1_PIN_ATMEGA);
  servo2.attach(SERVO2_PIN_ATMEGA);
  servo3.attach(SERVO3_PIN_ATMEGA);
  // servo4.attach(SERVO4_PIN_ATMEGA); // Bỏ comment nếu dùng servo4

  // Vị trí ban đầu
  servo1.write(90);
  servo2.write(90);
  servo3.write(90);
  // servo4.write(90);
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

  // Bước 1: Đưa tay xuống
  servo1.write(60); delay(700);
  // Bước 2: Kẹp vào hộp
  servo2.write(120); delay(700);
  // Bước 3: Nâng hộp lên
  servo1.write(90); delay(700);
  // Bước 4: Xoay tay
  servo3.write(60); delay(700);
  // Bước 5: Mở kẹp
  servo2.write(90); delay(700);
  // Bước 6: Trả về vị trí ban đầu
  servo1.write(90);
  servo3.write(90);
  delay(700);

  Serial.println("[ATmega328P] Gap hop hoan tat cho mau: " + detectedColor);
  Serial.println("-----------------------------------");
}