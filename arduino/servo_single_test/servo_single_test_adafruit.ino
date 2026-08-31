#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

// สร้าง Object สำหรับโมดูล PCA9685 ให้ชื่อ pwm
// Address ค่า Default คือ 0x40
Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver();

#define servoMin 150
#define servoMax 600

const uint8_t PCA_CHANNEL = 0;

void setServoAngle(uint8_t channel, int angle) {
  angle = constrain(angle, 0, 180);
  uint16_t pulse = map(angle, 0, 180, servoMin, servoMax);

  pwm.setPWM(channel, 0, pulse);

  Serial.print("CH");
  Serial.print(channel);
  Serial.print(" angle=");
  Serial.print(angle);
  Serial.print(" pulse=");
  Serial.println(pulse);
}

void setup() {
  Serial.begin(9600);
  Wire.begin();

  pwm.begin();
  pwm.setPWMFreq(50);

  delay(200);
  Serial.println("BOOT: ADAFRUIT_SINGLE_SERVO_TEST");
  setServoAngle(PCA_CHANNEL, 90);

  Serial.println("READY: send 0:30 or 0:90 or 0:150");
}

void loop() {
  if (Serial.available() > 0) {
    String payload = Serial.readStringUntil('\n');
    payload.trim();

    if (payload.length() == 0) {
      return;
    }

    int separator = payload.indexOf(':');
    if (separator > 0 && separator < payload.length() - 1) {
      int channel = payload.substring(0, separator).toInt();
      int angle = payload.substring(separator + 1).toInt();

      if (channel == 0) {
        setServoAngle(PCA_CHANNEL, angle);
      } else {
        Serial.println("IGNORE: This test file only uses PCA channel 0");
      }
    } else {
      Serial.println("FORMAT: <channel>:<angle>");
    }
  }
}
