from __future__ import annotations
from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field, field_validator

RepairStatus = Literal["waiting_parts", "repairing", "completed"]

class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1)

class LoginResponse(BaseModel):
    message:  str
    user_id:  int
    username: str

class RepairBase(BaseModel):
    device_name: str        = Field(..., min_length=1, max_length=100)
    problem:     str        = Field(..., min_length=1)
    status:      RepairStatus = "waiting_parts"
    image_path:  Optional[str] = None

class RepairCreate(RepairBase):
    user_id: int = Field(..., gt=0)

    @field_validator("device_name")
    @classmethod
    def device_name_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("device_name must not be blank")
        return v.strip()

class RepairUpdate(BaseModel):
    device_name: Optional[str]        = Field(None, max_length=100)
    problem:     Optional[str]        = None
    status:      Optional[RepairStatus] = None
    image_path:  Optional[str]        = None

class RepairResponse(RepairBase):
    id:         int
    user_id:    int
    created_at: datetime

    model_config = {"from_attributes": True}

class UserResponse(BaseModel):
    id:       int
    username: str

    model_config = {"from_attributes": True}
