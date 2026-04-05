import os
import shutil
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, Query, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

import models
import schemas
import crud
from database import engine, get_db

# สร้างตารางข้อมูล
models.Base.metadata.create_all(bind=engine)

# สร้างโฟลเดอร์เก็บรูปภาพถ้ายังไม่มี
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

app = FastAPI(title="Repair Shop API")

# อนุญาต CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ให้เข้าถึงรูปภาพผ่าน URL ได้ (เช่น http://127.0.0.1:8000/uploads/image.jpg)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# --- AUTH ---
@app.post("/login", response_model=schemas.LoginResponse)
def login(data: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, data.username, data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return {"message": "Login successful", "user_id": user.id, "username": user.username}

# --- REPAIRS ---
@app.get("/repairs", response_model=List[schemas.RepairResponse])
def get_repairs(user_id: Optional[int] = None, db: Session = Depends(get_db)):
    return crud.get_repairs(db, user_id=user_id)

@app.get("/repairs/{repair_id}", response_model=schemas.RepairResponse)
def get_repair(repair_id: int, db: Session = Depends(get_db)):
    repair = crud.get_repair(db, repair_id)
    if not repair:
        raise HTTPException(status_code=404, detail="Repair not found")
    return repair

@app.post("/repairs", response_model=schemas.RepairResponse, status_code=201)
def create_repair(data: schemas.RepairCreate, db: Session = Depends(get_db)):
    return crud.create_repair(db, data)

@app.put("/repairs/{repair_id}", response_model=schemas.RepairResponse)
def update_repair(repair_id: int, data: schemas.RepairUpdate, db: Session = Depends(get_db)):
    repair = crud.update_repair(db, repair_id, data)
    if not repair:
        raise HTTPException(status_code=404, detail="Repair not found")
    return repair

@app.delete("/repairs/{repair_id}", status_code=204)
def delete_repair(repair_id: int, db: Session = Depends(get_db)):
    if not crud.delete_repair(db, repair_id):
        raise HTTPException(status_code=404, detail="Repair not found")

# --- IMAGE UPLOAD ---
@app.post("/upload-photo")
async def upload_photo(file: UploadFile = File(...)):
    # บันทึกไฟล์ลงโฟลเดอร์ uploads
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"filename": file.filename, "url": f"/uploads/{file.filename}"}
