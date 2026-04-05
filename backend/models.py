from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, ForeignKey, func
)
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = "users"

    id       = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50),  unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)

    # one-to-many: User → Repairs
    repairs = relationship("Repair", back_populates="owner", cascade="all, delete")

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username!r}>"


class Repair(Base):
    __tablename__ = "repairs"

    id          = Column(Integer,      primary_key=True, index=True, autoincrement=True)
    user_id     = Column(Integer,      ForeignKey("users.id"), nullable=False)
    device_name = Column(String(100),  nullable=False)
    problem     = Column(Text,         nullable=False)
    status      = Column(String(50),   nullable=False, default="waiting_parts")
    image_path  = Column(String(255),  nullable=True)
    created_at  = Column(DateTime,     server_default=func.now(), nullable=False)

    # many-to-one: Repair → User
    owner = relationship("User", back_populates="repairs")

    def __repr__(self) -> str:
        return (
            f"<Repair id={self.id} device={self.device_name!r} "
            f"status={self.status!r}>"
        )
