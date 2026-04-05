"""
seed.py - รัน Script นี้เพื่อสร้างข้อมูลทดสอบในฐานข้อมูล
Usage: python seed.py
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

import bcrypt
from database import SessionLocal, engine
import models

# สร้างตารางถ้ายังไม่มี
models.Base.metadata.create_all(bind=engine)

def hash_pw(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def seed():
    db = SessionLocal()
    try:
        # ลบข้อมูลเก่าออกก่อน (optional)
        db.query(models.Repair).delete()
        db.query(models.User).delete()
        db.commit()

        # สร้าง Users
        admin    = models.User(username="admin",    password=hash_pw("password123"))
        techuser = models.User(username="techuser", password=hash_pw("password123"))
        db.add_all([admin, techuser])
        db.commit()
        db.refresh(admin)
        db.refresh(techuser)

        # สร้าง Repair Records
        repairs = [
            models.Repair(user_id=admin.id,    device_name="Dell Inspiron 15",     problem="Screen cracked, no display output",              status="waiting_parts"),
            models.Repair(user_id=admin.id,    device_name="HP EliteBook 840",     problem="Keyboard unresponsive after liquid spill",        status="repairing"),
            models.Repair(user_id=techuser.id, device_name="Lenovo ThinkPad X1",   problem="Battery drains in under 30 minutes",             status="completed"),
            models.Repair(user_id=techuser.id, device_name="ASUS ROG Strix G15",   problem="Overheating, shuts down under load",             status="repairing"),
            models.Repair(user_id=admin.id,    device_name="Apple MacBook Pro 14", problem="Trackpad clicking randomly without input",        status="waiting_parts"),
        ]
        db.add_all(repairs)
        db.commit()

        print("✅ Seed complete!")
        print(f"   Users   : admin, techuser (password: password123)")
        print(f"   Repairs : {len(repairs)} records created")

    except Exception as e:
        db.rollback()
        print(f"❌ Seed failed: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
