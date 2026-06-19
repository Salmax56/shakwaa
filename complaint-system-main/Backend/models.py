from sqlalchemy import Column, Integer, String, Boolean, Text, DateTime, ForeignKey, Enum
from cryptography.fernet import Fernet
import os, base64

def _get_cipher():
    key = os.getenv("ENCRYPT_KEY")
    if not key:
        key = base64.urlsafe_b64encode(b"shakwaa_system_2026_secret_key!@").decode()
    return Fernet(key.encode() if len(key) == 44 else base64.urlsafe_b64encode(key.encode()[:32]))

def encrypt_field(value: str) -> str:
    if not value: return value
    try: return _get_cipher().encrypt(value.encode()).decode()
    except: return value

def decrypt_field(value: str) -> str:
    if not value: return value
    try: return _get_cipher().decrypt(value.encode()).decode()
    except: return value
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from DB import Base
import enum


# ═══════════════════════════════════════
# Enums
# ═══════════════════════════════════════

class UserRole(str, enum.Enum):
    admin = "admin"
    agent = "agent"
    user  = "user"

class ComplaintStatus(str, enum.Enum):
    pending    = "pending"
    processing = "processing"
    solved     = "solved"
    rejected   = "rejected"

class ComplaintPriority(str, enum.Enum):
    normal = "normal"
    high   = "high"
    urgent = "urgent"


# ═══════════════════════════════════════
# Department — الجهات الحكومية
# ═══════════════════════════════════════

class Department(Base):
    __tablename__ = "departments"

    id    = Column(Integer, primary_key=True, index=True)
    name  = Column(String(150), nullable=False, unique=True)
    email = Column(String(150), nullable=True)   # إيميل وحدة الشكاوى في الوزارة

    users      = relationship("User",      back_populates="department")
    complaints = relationship("Complaint", back_populates="department")


# ═══════════════════════════════════════
# Location — المحافظات
# ═══════════════════════════════════════

class Location(Base):
    __tablename__ = "locations"

    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String(100), nullable=False, unique=True)
    risk_level = Column(String(50), default="normal")

    complaints = relationship("Complaint", back_populates="location")


# ═══════════════════════════════════════
# User — المستخدمون
# ═══════════════════════════════════════

class User(Base):
    __tablename__ = "users"

    id         = Column(Integer, primary_key=True, index=True)
    full_name  = Column(String(150), nullable=False)
    email      = Column(String(150), unique=True, index=True, nullable=False)
    password   = Column(String(255), nullable=False)
    role       = Column(Enum(UserRole), default=UserRole.user)
    active     = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # موظف الدعم مرتبط بجهة معينة (nullable للمواطن العادي)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    department    = relationship("Department", back_populates="users")

    comments = relationship("ComplaintComment", back_populates="author")


# ═══════════════════════════════════════
# Complaint — الشكاوى
# ═══════════════════════════════════════

class Complaint(Base):
    __tablename__ = "complaints"

    id          = Column(Integer, primary_key=True, index=True)
    title       = Column(String(255), nullable=False)
    category    = Column(String(50),  nullable=False)
    priority    = Column(Enum(ComplaintPriority), default=ComplaintPriority.normal)
    description = Column(Text, nullable=False)
    status      = Column(Enum(ComplaintStatus),   default=ComplaintStatus.pending)
    ai_summary  = Column(Text, nullable=True)

    # العلاقة بالمحافظة والجهة
    location_id   = Column(Integer, ForeignKey("locations.id"),   nullable=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    location      = relationship("Location",   back_populates="complaints")
    department    = relationship("Department", back_populates="complaints")

    # بيانات مقدّم الشكوى
    is_anonymous = Column(Boolean, default=False)
    user_id      = Column(Integer, ForeignKey("users.id"), nullable=True)
    full_name    = Column(String(150), nullable=True)   # اسم المواطن
    national_id  = Column(String(255), nullable=True)   # الرقم القومي — مشفّر
    phone        = Column(String(20),  nullable=True)
    address      = Column(String(255), nullable=True)   # العنوان التفصيلي

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    comments    = relationship("ComplaintComment",   back_populates="complaint", cascade="all, delete-orphan")
    attachments = relationship("ComplaintAttachment", back_populates="complaint", cascade="all, delete-orphan")


# ═══════════════════════════════════════
# ComplaintComment — التعليقات
# ═══════════════════════════════════════

class ComplaintComment(Base):
    __tablename__ = "complaint_comments"

    id           = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"))
    user_id      = Column(Integer, ForeignKey("users.id"))
    text         = Column(Text, nullable=False)
    created_at   = Column(DateTime(timezone=True), server_default=func.now())

    complaint = relationship("Complaint", back_populates="comments")
    author    = relationship("User",      back_populates="comments")


# ═══════════════════════════════════════
# ComplaintAttachment — المرفقات
# ═══════════════════════════════════════

class ComplaintAttachment(Base):
    __tablename__ = "complaint_attachments"

    id           = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"))
    
    # تم تعديل الحقول لتطابق الـ Schemas والواجهة الأمامية
    file_url     = Column(String(500), nullable=False) 
    public_id    = Column(String(255), nullable=True)
    file_type    = Column(String(50))
    file_name    = Column(String(255), nullable=True)
    file_size    = Column(Integer, nullable=True)
    width        = Column(Integer, nullable=True)
    height       = Column(Integer, nullable=True)
    ai_analysis  = Column(Text, nullable=True)
    created_at   = Column(DateTime(timezone=True), server_default=func.now())

    complaint = relationship("Complaint", back_populates="attachments")


# ═══════════════════════════════════════
# Suggestion — المقترحات
# ✅ تم إضافة الحقول المفقودة
# ═══════════════════════════════════════

class Suggestion(Base):
    __tablename__ = "suggestions"

    id          = Column(Integer, primary_key=True, index=True)
    title       = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())