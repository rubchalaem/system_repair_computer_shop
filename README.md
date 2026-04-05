ระบบร้านซ่อมคอมพิวเตอร์: บันทึกอาการเสีย,ถ่ายภาพอุปกรณ์,ติดตามสถานะ(รออะไหล่,กำลังซ่อม,เสร็จสิ้น)

ณัชชา ศรีประยูร 661310014
อนรรฆวี รูปแฉล้ม 661310267

เซคเช้า
# 🔧 ระบบร้านซ่อมคอมพิวเตอร์ (Computer Repair Shop Management System)

— การพัฒนาโมบายแอปพลิเคชันด้วย Flet + FastAPI + MariaDB

---

## 1. หลักการและเหตุผลของโปรเจกต์

ร้านซ่อมคอมพิวเตอร์ในปัจจุบันมักจดบันทึกการรับซ่อมด้วยกระดาษหรือ Spreadsheet ซึ่งเสี่ยงต่อการสูญหาย  
โครงงานนี้จึงพัฒนา **ระบบบริหารจัดการงานซ่อม** แบบดิจิทัล ที่ช่วยให้ช่างสามารถ:

- บันทึกอาการเสียและข้อมูลอุปกรณ์ พร้อมแนบรูปถ่าย
- ติดตามสถานะการซ่อมแบบ Real-time (`รออะไหล่ / กำลังซ่อม / เสร็จสิ้น`)
- ค้นหาและแก้ไขข้อมูลงานซ่อมได้ตลอดเวลาผ่านโมบายแอปพลิเคชัน

ระบบแบ่งสถาปัตยกรรมออกเป็น 3 ชั้น: **Flet (UI) → FastAPI (API) → MariaDB (Database)**

---

## 2. โครงสร้างโปรเจกต์

```
repairshop/
│
├── backend/
│   ├── main.py        ← FastAPI app + API endpoints (CRUD ครบถ้วน)
│   ├── database.py    ← SQLAlchemy engine & session factory
│   ├── models.py      ← ORM models (User, Repair)
│   ├── schemas.py     ← Pydantic validation models
│   ├── crud.py        ← Database helper functions
│   └── uploads/       ← โฟลเดอร์เก็บรูปภาพที่อัปโหลด
│
├── frontend/
│   └── app.py         ← Flet mobile UI (4 หน้าจอ)
│
├── database/
│   └── schema.sql     ← SQL สร้างตารางและข้อมูลตัวอย่าง
│
├── seed.py            ← Script สร้างข้อมูลทดสอบ
└── README.md
```

---

## 3. แผนผังโครงสร้างฐานข้อมูล (ER Diagram)

```
┌─────────────────────┐          ┌──────────────────────────────────┐
│        users        │          │             repairs               │
├─────────────────────┤          ├──────────────────────────────────┤
│ id        INT (PK)  │◄────┐    │ id          INT (PK, AUTO)       │
│ username  VARCHAR50 │     └────│ user_id     INT (FK → users.id)  │
│ password  VARCHAR255│          │ device_name VARCHAR(100)          │
└─────────────────────┘          │ problem     TEXT                  │
                                 │ status      VARCHAR(50)           │
                                 │ image_path  VARCHAR(255) NULL     │
                                 │ created_at  TIMESTAMP             │
                                 └──────────────────────────────────┘

Relationship: users (1) ──────< (many) repairs
              ON DELETE CASCADE / ON UPDATE CASCADE
```

> **หมายเหตุ:** ER Diagram แบบกราฟิก อยู่ในเอกสารรายงาน

---

## 4. คุณสมบัติของแอปพลิเคชัน (Features)

| หน้าจอ | คุณสมบัติ |
|--------|-----------|
| 🔐 **Login** | ยืนยันตัวตนด้วย Username & Password (bcrypt) |
| 📋 **Dashboard** | แสดงรายการงานซ่อมทั้งหมด พร้อม Badge สถานะ |
| ➕ **New Ticket** | เพิ่มงานซ่อมใหม่ พร้อมอัปโหลดรูปถ่ายอุปกรณ์ |
| 🔍 **Ticket Detail** | ดูรายละเอียด / อัปเดตสถานะ / ลบงานซ่อม |

### สถานะการซ่อม

| Status | ความหมาย |
|--------|-----------|
| `waiting_parts` | ⏳ รออะไหล่ |
| `repairing` | 🔧 กำลังซ่อม |
| `completed` | ✅ ซ่อมเสร็จแล้ว |

---

## 5. Pydantic Data Validation (schemas.py)

ระบบตรวจสอบข้อมูลทุก Request ผ่าน Pydantic Models โดยอัตโนมัติ:

```python
# ตัวอย่างการ Validate ที่ใช้จริงในโปรเจกต์
class RepairCreate(BaseModel):
    user_id:     int   = Field(..., gt=0)           # ต้องมากกว่า 0
    device_name: str   = Field(..., min_length=1, max_length=100)  # ห้ามว่าง
    problem:     str   = Field(..., min_length=1)
    status: Literal["waiting_parts", "repairing", "completed"]     # จำกัดค่าที่อนุญาต
    image_path:  Optional[str] = None
```

ถ้าส่งข้อมูลผิด (เช่น `status: "broken"`) ระบบจะตอบกลับ **HTTP 422** ทันที

---

## 6. แผนผังการทำงานของ API (API Endpoints)

| Method | Endpoint | คำอธิบาย |
|--------|----------|-----------|
| `POST` | `/login` | เข้าสู่ระบบ |
| `POST` | `/repairs` | สร้างงานซ่อมใหม่ |
| `GET` | `/repairs` | ดูรายการงานซ่อมทั้งหมด |
| `GET` | `/repairs/{id}` | ดูงานซ่อมรายการเดียว |
| `PUT` | `/repairs/{id}` | แก้ไขงานซ่อม (เช่น อัปเดตสถานะ) |
| `DELETE` | `/repairs/{id}` | ลบงานซ่อม |
| `POST` | `/upload-photo` | อัปโหลดรูปภาพอุปกรณ์ |

> Swagger UI (ภาพถ่ายแบบ Interactive): **http://127.0.0.1:8000/docs**

### ตัวอย่าง Request & Response

**POST /login**
```json
// Request
{ "username": "admin", "password": "password123" }

// Response 200
{ "message": "Login successful", "user_id": 1, "username": "admin" }
```

**POST /repairs**
```json
// Request
{
  "user_id": 1,
  "device_name": "Dell XPS 13",
  "problem": "ไม่ติด หลังโดนน้ำ",
  "status": "waiting_parts"
}

// Response 201
{
  "id": 6, "user_id": 1, "device_name": "Dell XPS 13",
  "problem": "ไม่ติด หลังโดนน้ำ", "status": "waiting_parts",
  "image_path": null, "created_at": "2026-04-02T22:00:00"
}
```

**PUT /repairs/{id}** — อัปเดตสถานะ
```json
{ "status": "completed" }
```

**DELETE /repairs/{id}** → `204 No Content`

---

## 7. วิธีติดตั้งและรันโปรเจกต์

### ความต้องการของระบบ
- Python 3.11+
- MariaDB / MySQL
- pip packages (ดูด้านล่าง)

### ติดตั้ง Dependencies

```bash
python -m pip install fastapi uvicorn sqlalchemy pymysql bcrypt flet requests python-multipart
```

### ขั้นตอนการรัน

**ขั้นที่ 1 — เตรียมฐานข้อมูล**
```sql
-- รันใน MariaDB shell หรือ phpMyAdmin
SOURCE database/schema.sql;
```

**ขั้นที่ 2 — ตรวจสอบ database.py**
```python
# backend/database.py
DATABASE_URL = "mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/repair_shop"
```

**ขั้นที่ 3 — รัน Backend**
```bash
python -m uvicorn main:app --reload --app-dir backend
```

**ขั้นที่ 4 — รัน Frontend** (เปิด Terminal ใหม่)
```bash
python frontend/app.py
```

---

## 8. ข้อมูลสำหรับทดสอบ (Demo Credentials)

```
Username: admin      Password: password123
Username: techuser   Password: password123
```

> รัน `python seed.py` เพื่อสร้างข้อมูลทดสอบใหม่หากฐานข้อมูลว่างเปล่า

---

## 9. ข้อมูลตัวอย่างในระบบ

| ID | ผู้ใช้ | อุปกรณ์ | อาการ | สถานะ |
|----|-------|---------|-------|-------|
| 1 | admin | Dell Inspiron 15 | หน้าจอแตก ไม่มีสัญญาณ | waiting_parts |
| 2 | admin | HP EliteBook 840 | คีย์บอร์ดไม่ตอบสนอง หลังน้ำหก | repairing |
| 3 | techuser | Lenovo ThinkPad X1 | แบตหมดเร็ว ใช้ไม่ถึง 30 นาที | completed |
| 4 | techuser | ASUS ROG Strix G15 | ร้อนมาก ดับเองขณะใช้งาน | repairing |
| 5 | admin | Apple MacBook Pro 14 | Trackpad กดเองโดยไม่ได้สั่ง | waiting_parts |

---

## 10. สถาปัตยกรรมระบบ (Architecture)

```
┌──────────────────┐    HTTP/JSON     ┌──────────────────────┐
│                  │ ────────────────►│                      │
│  Flet Frontend   │                  │  FastAPI Backend     │
│  (app.py)        │ ◄────────────────│  (main.py)           │
│                  │    JSON Response │                      │
└──────────────────┘                  └──────────┬───────────┘
       ↑                                          │ SQLAlchemy ORM
  Mobile-style UI                                 ▼
  (400px wrapper)                      ┌──────────────────────┐
                                       │      MariaDB         │
                                       │  repair_shop DB      │
                                       │  ├── users           │
                                       │  └── repairs         │
                                       └──────────────────────┘
```

---

## 11. ภาพตัวอย่างหน้าจอ (Screenshots)

> ภาพถ่ายจากแอปพลิเคชันจริง อยู่ในเอกสารรายงาน

| หน้าจอ | คำอธิบาย |
|--------|-----------|
| Login Screen | หน้าเข้าสู่ระบบ มีช่องกรอก Username/Password |
| Dashboard | รายการงานซ่อมทั้งหมด พร้อม Badge สีตามสถานะ |
| New Ticket | ฟอร์มเพิ่มงานซ่อมใหม่ พร้อมปุ่มเลือกรูปถ่าย |
| Ticket Detail | รายละเอียดงานซ่อม, Dropdown อัปเดตสถานะ, ปุ่มลบ |

---

## 12. หมายเหตุ

- Password ถูก Hash ด้วย **bcrypt** (ปลอดภัย ไม่เก็บ Plain Text)
- รูปภาพถูกเก็บไว้ที่ `backend/uploads/` และเข้าถึงได้ผ่าน `http://127.0.0.1:8000/uploads/filename.jpg`
- CORS เปิดให้ทุก Origin สำหรับการพัฒนา (ควรจำกัดใน Production)
- Swagger UI ที่ `/docs` แสดง API Documentation แบบ Interactive พร้อม Schema จาก Pydantic
