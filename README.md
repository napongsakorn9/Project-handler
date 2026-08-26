# AI Robotic Arm with Hand Tracking

โครงการนี้ใช้กล้องเว็บแคมและ MediaPipe ในการตรวจจับมือ จากนั้นแปลง Landmark ของมือเป็น feature vector เพื่อให้ ML model ทำนายท่าทาง และส่งคำสั่งไปควบคุม Arduino UNO สำหรับแขนกลแบบ Servo

## ภาพรวม
- ตรวจจับมือแบบ real-time จากกล้อง
- แปลงข้อมูลมือเป็น feature vector
- ใช้ Random Forest classifier ทำนายท่าทาง เช่น idle, left, right, near, far, grip
- ส่งค่า servo ไปยัง Arduino UNO ผ่าน serial
- สามารถใช้ร่วมกับโฟลเดอร์ dataset เพื่อเก็บข้อมูลเองและเทรนโมเดล

## ข้อกำหนดเบื้องต้น
- Python 3.10 หรือใหม่กว่า
- กล้องเว็บแคมที่ใช้งานได้
- Arduino UNO (ถ้าต้องการส่งสัญญาณจริงไปควบคุม arm)
- macOS / Linux / Windows

## โครงสร้างโปรเจค
- `main.py` — จุดเริ่มต้นหลักของโปรแกรม
- `live_predict.py` — ทดสอบ live prediction จากกล้องและส่งคำสั่งไป Arduino ได้
- `preview_app.py` — preview live hand tracking / smooth motion testing
- `data_collection.py` — เก็บ dataset จากมือเพื่อเทรนโมเดล
- `train_model.py` — เทรน model จาก `datasets/labels.csv`
- `ai_arm/` — โมดูลสำหรับ hand tracking, feature extraction, model, serial bridge
- `arduino/uno_arm_controller/uno_arm_controller.ino` — firmware สำหรับ Arduino
- `datasets/` — ไฟล์ dataset และ labels
- `models/` — ไฟล์ model ที่เทรนแล้ว

## Quick Start สำหรับเครื่องใหม่
ทำตามขั้นตอนนี้โดยตรงหลัง clone โครงการ

### 1) สร้าง virtual environment
```bash
cd /Users/nanine/machine
python3 -m venv .venv
source .venv/bin/activate
```

บน Windows PowerShell:
```powershell
cd C:\path\to\machine
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) ติดตั้ง dependencies จาก requirements
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

ถ้าต้องการสอบว่าติดตั้งครบแล้ว ให้รัน:
```bash
python -c "import cv2, mediapipe, sklearn, joblib, serial; print('OK')"
```

### 3) ถ้ายังไม่มี model ให้เก็บ dataset ก่อน
```bash
python data_collection.py
```

คำสั่งกดในหน้าต่างกล้อง:
- `i` = idle
- `l` = left
- `r` = right
- `n` = near
- `f` = far
- `g` = grip
- `q` = quit

### 4) เทรนโมเดล
```bash
python train_model.py
```

หลังเทรนสำเร็จ จะเกิดไฟล์ใน `models/` และ `datasets/labels.csv`

### 5) ทดสอบ detection แบบ live จากกล้อง
```bash
python live_predict.py --camera 0
```

หากต้องการส่งสัญญาณไป Arduino แบบ real-time:
```bash
python live_predict.py --camera 0 --port /dev/ttyUSB0
```

บน Windows:
```bash
python live_predict.py --camera 0 --port COM3
```

### 6) รันโปรแกรมหลัก
```bash
python main.py --camera 0
```

ถ้าต้องการใช้ preview แบบไม่มี model:
```bash
python main.py --camera 0 --preview
```

## Arduino Setup
1. เปิดไฟล์ [arduino/uno_arm_controller/uno_arm_controller.ino](arduino/uno_arm_controller/uno_arm_controller.ino)
2. อัปโหลดลง Arduino UNO ผ่าน Arduino IDE
3. ตรวจสอบ Serial Port ที่ใช้ เช่น `/dev/ttyUSB0` บน Linux/macOS หรือ `COM3` บน Windows

## สิ่งที่ต้องตรวจสอบก่อนรันบนเครื่องอื่น
- Python 3.10+ ถูกติดตั้งแล้ว
- กล้องสามารถใช้งานได้จริง
- กล้องมีสิทธิ์เข้าถึงบน macOS/Windows
- `requirements.txt` ถูกติดตั้งครบทุก package
- `datasets/labels.csv` มีข้อมูลก่อนเทรนโมเดล
- หากไม่มี model ให้รัน `python train_model.py` ก่อน `python live_predict.py`

## Troubleshooting

### ModuleNotFoundError: No module named 'sklearn'
```bash
pip install -r requirements.txt
```

### MediaPipe import error
```bash
pip install mediapipe==0.10.14
```

### กล้องไม่เปิด
- ตรวจว่า webcam ทำงานปกติ
- ตรวจสิทธิ์ใช้กล้องในระบบ
- ลองเปลี่ยน `--camera 0` เป็น `--camera 1` หรือ `--camera 2`

### Arduino ไม่ต่อได้
- ตรวจ Serial Port
- ใช้ Arduino IDE เพื่อดู port ที่ปรากฏ
- ตรวจว่า firmware ถูก upload แล้ว

## Pipeline ของโปรเจค
- กล้องถ่ายภาพ → MediaPipe Hands
- landmark มือ → feature extraction
- ML model ทำนาย gesture
- กำหนด command ให้ servo
- ส่งคำสั่งไปยัง Arduino Uno ผ่าน Serial

## ข้อแนะนำสำหรับการใช้งานจริง
- ควรเก็บ dataset ในสภาพแสงและมุมกล้องเดียวกันกับตอนใช้งานจริง
- ควรเพิ่มจำนวน sample ต่อคลาสให้เพียงพอเพื่อให้โมเดลแม่นยำขึ้น
- ถ้า prediction ผิดบ่อย ให้เก็บชุดข้อมูลใหม่และ re-train

## สรุปคำสั่งที่ใช้บ่อย
```bash
cd /Users/nanine/machine
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python train_model.py
python live_predict.py --camera 0
```

หากใช้ Arduino:
```bash
python live_predict.py --camera 0 --port /dev/ttyUSB0
```

---

> สำหรับเครื่องใหม่: ติดตั้งตาม requirements แล้วรันตาม Quick Start ข้างบน จะสามารถเริ่มทดสอบ live prediction ได้ทันทีโดยไม่ต้องคาดเดาแพ็กเกจเพิ่มเติม
