# AI Hand-Controlled Robotic Arm with PCA9685 and 6 Servos

โปรเจคนี้เป็นระบบควบคุมแขนกลด้วยมือแบบ real-time โดยใช้กล้องเว็บแคมและ MediaPipe เพื่อจับตำแหน่งมือ จากนั้นแปลงค่ามือเป็นพิกัดแบบต่อเนื่อง แล้วส่งคำสั่งแบบ full 6-servo state ไปยัง Arduino UNO ที่ควบคุม PCA9685 เพื่อสั่งงาน Servo ทั้ง 6 ตัว

## ภาพรวม
- ตรวจจับมือแบบ real-time จากกล้อง
- ใช้ตำแหน่งมือเป็น input แบบ continuous control ไม่ใช่ fixed label อย่างเดียว
- คำนวณค่า servo สำหรับฐาน/ข้อศอก/จับของแขนกล
- ส่งข้อมูล 6 ตัวไปยัง PCA9685 ผ่าน Arduino UNO
- คงค่าตำแหน่งเดิมไว้เมื่อมือหยุด เพื่อให้แขนกล hold position อย่างเรียบ
- เหมาะสำหรับการสาธิต “แขนกลขยับตามมือ” แบบ live demo

## เทคโนโลยีหลัก
- Python 3.10+
- OpenCV + MediaPipe
- scikit-learn สำหรับโมเดลทำนายท่าทาง
- Arduino UNO + PCA9685 + 6 Servo
- serial communication ผ่าน USB

## โครงสร้างโปรเจค
- `live_predict.py` — ไฟล์หลักสำหรับโชว์แบบ real-time hand-following arm control
- `main.py` — ไฟล์ตัวอย่าง/legacy entry point ที่ไม่ใช่ flow หลักสำหรับ demo นี้
- `ai_arm/gesture_controller.py` — map ตำแหน่งมือไปเป็นค่า servo แบบ continuous
- `ai_arm/servo_control.py` — stateful servo controller สำหรับ smooth motion และ hold position
- `ai_arm/serial_bridge.py` — ส่งข้อมูลไปยัง Arduino ผ่าน serial
- `arduino/uno_arm_controller/uno_arm_controller.ino` — firmware สำหรับรับ packet 6-servo แล้ว apply ไป PCA9685
- `diagnostics/arm_hardware_debug_guide.md` — checklist สำหรับ debug hardware เมื่อแขนไม่ขยับแม้ software ถูกแล้ว
- `tests/` — regression test สำหรับ controller และ serial logic

## ข้อกำหนดเบื้องต้น
- Python 3.10 หรือใหม่กว่า
- กล้องเว็บแคม
- Arduino UNO
- PCA9685 16-channel PWM driver
- Servo 6 ตัว
- macOS / Linux / Windows

## Quick Start

### 1) สร้าง virtual environment
```bash
cd /Users/nanine/machine
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:
```powershell
cd C:\path\to\machine
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) ติดตั้ง dependencies
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3) อัปโหลด firmware ลง Arduino
เปิดไฟล์:
- `arduino/uno_arm_controller/uno_arm_controller.ino`

แล้ว upload ลง Arduino UNO โดยให้แน่ใจว่า:
- PCA9685 เชื่อมต่อถูกต้อง
- SDA = 18, SCL = 19 สำหรับ Arduino Uno Q
- GND ร่วมกัน
- PCA9685 มีไฟ 5V ที่เพียงพอ

### 4) รัน live demo
```bash
python live_predict.py --camera 0 --port /dev/tty.usbmodem26593757992
```

สำหรับ port ทั่วไป:
```bash
python live_predict.py --camera 0 --port /dev/ttyUSB0
```

บน Windows:
```bash
python live_predict.py --camera 0 --port COM3
```

## การทำงานของระบบ
1. กล้องจับมือ
2. MediaPipe สกัด landmark
3. hand position ถูกแปลงเป็นตำแหน่ง servo แบบต่อเนื่อง
4. Python ส่ง packet 6-servo state ไป Arduino
5. Arduino parse packet และ apply ให้ PCA9685
6. PCA9685 ปล่อย PWM ให้ Servo 6 ตัว
7. เมื่อมือหยุด ระบบจะ hold ค่าปัจจุบันไว้

## ตัวอย่าง packet ที่ส่งไป Arduino
```text
1:110,2:90,3:95,4:90,5:90,6:20
```

นี่หมายถึง:
- Servo 1 = 110°
- Servo 2 = 90°
- Servo 3 = 95°
- Servo 4 = 90°
- Servo 5 = 90°
- Servo 6 = 20°

## การ debug เมื่อไม่ขยับ
ใช้ไฟล์:
- `diagnostics/arm_hardware_debug_guide.md`

ตรวจสอบสิ่งต่อไปนี้:
- 5V ของ PCA9685
- GND ร่วมกัน
- I2C wiring ถูกต้อง
- Servo ตัวเดียวก่อน
- จ่ายไฟให้ servo 6 ตัวตามความต้องการ

## Troubleshooting

### ModuleNotFoundError: No module named 'sklearn'
```bash
pip install -r requirements.txt
```

### มองไม่เห็น Arduino / serial port
- ตรวจ port ที่ใช้ด้วย Arduino IDE
- ลอง `ls /dev/tty.*` หรือดู Device Manager
- ใช้พอร์ตที่ตรงกับ Uno Q หรือ USB serial ที่ได้มา

### กล้องไม่เปิด
- เปลี่ยน `--camera 0` เป็น `--camera 1` หรือ `--camera 2`
- ตรวจสิทธิ์กล้องของระบบ

### แขนไม่ขยับแม้ส่งข้อมูล
- ตรวจ GND และไฟ PCA9685
- ทดสอบ servo ตัวเดียวก่อน
- ตรวจ channel mapping ใน PCA9685
- ดู debug print บน Arduino serial monitor

## สรุปคำสั่งที่ใช้บ่อย
```bash
cd /Users/nanine/machine
source .venv/bin/activate
pip install -r requirements.txt
python live_predict.py --camera 0 --port /dev/tty.usbmodem26593757992
```

---

> สำหรับ demo แบบแขนกลขยับตามมือจริง: ใช้ไฟล์ `live_predict.py` เป็น entry point หลัก ไม่ใช่ `main.py`
