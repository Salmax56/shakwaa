from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional, List
from datetime import datetime


# ═══════════════════════════════════════
# Auth
# ═══════════════════════════════════════

class UserRegister(BaseModel):
    full_name: str
    email:     EmailStr
    password:  str

class UserLogin(BaseModel):
    email:    EmailStr
    password: str

class LoginResponse(BaseModel):
    access_token: str
    role:         str
    full_name:    str
    user_id:      int


# ═══════════════════════════════════════
# Users
# ═══════════════════════════════════════

class UserCreate(BaseModel):
    full_name: str
    email:     EmailStr
    role:      str = "agent"

class UserResponse(BaseModel):
    id:        int
    full_name: str
    email:     str
    role:      str
    active:    bool

    model_config = ConfigDict(from_attributes=True)


# ═══════════════════════════════════════
# Departments & Locations (للـ dropdowns)
# ═══════════════════════════════════════

class DepartmentResponse(BaseModel):
    id:    int
    name:  str
    email: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class LocationResponse(BaseModel):
    id:         int
    name:       str
    risk_level: str

    model_config = ConfigDict(from_attributes=True)


# ═══════════════════════════════════════
# Comments
# ═══════════════════════════════════════

class CommentCreate(BaseModel):
    complaint_id: int
    text:         str

class CommentResponse(BaseModel):
    id:         int
    text:       str
    user_id:    int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AttachmentResponse(BaseModel):
    id:          int
    file_url:    str
    file_type:   str
    file_name:   Optional[str] = None
    file_size:   Optional[int] = None
    width:       Optional[int] = None
    height:      Optional[int] = None
    ai_analysis: Optional[str] = None
    created_at:  datetime

    model_config = ConfigDict(from_attributes=True)


# ═══════════════════════════════════════
# Complaints
# ═══════════════════════════════════════

class ComplaintCreate(BaseModel):
    title:        str
    category:     str
    priority:     str           = "normal"   # الـ AI هو اللي بيحدده — القيمة دي fallback بس
    description:  str
    is_anonymous: bool          = False
    location_id:  int
    # department_id محذوف من الفورم — الـ AI يحدده تلقائياً
    full_name:    Optional[str] = None
    national_id:  Optional[str] = None   # الرقم القومي (14 رقم)
    phone:        Optional[str] = None
    address:      Optional[str] = None   # العنوان التفصيلي

class ComplaintRouteResult(BaseModel):
    """نتيجة توجيه الـ AI للشكوى"""
    auto_assigned:    bool
    department_id:    Optional[int]  = None
    department_name:  Optional[str]  = None
    options:          Optional[list] = None
    reason:           Optional[str]  = None

class ComplaintResponse(BaseModel):
    id:            int
    title:         str
    category:      str
    priority:      str
    description:   str
    status:        str
    is_anonymous:  bool
    phone:         Optional[str] = None
    ai_summary:    Optional[str] = None
    created_at:    datetime
    comments:      List[CommentResponse]    = []
    attachments:   List[AttachmentResponse] = []

    model_config = ConfigDict(from_attributes=True)

class ComplaintStatusUpdate(BaseModel):
    status: str   # pending / processing / solved / rejected


# ═══════════════════════════════════════
# Suggestions
# ═══════════════════════════════════════

class SimilarSolution(BaseModel):
    """شكوى مشابهة اتحلت — تُرجع مع كل شكوى جديدة كاقتراحات"""
    id:            int
    title:         str
    category:      str
    solution_hint: str
    reason:        str

class ComplaintAddResponse(BaseModel):
    """رد إضافة الشكوى — يشمل التوجيه والاقتراحات"""
    message:    str
    id:         int
    routing:    dict
    similar:    List[SimilarSolution] = []
    email_sent: bool = False


class SuggestionCreate(BaseModel):
    title:       str
    description: str

class SuggestionResponse(BaseModel):
    id:          int
    title:       str
    description: str
    created_at:  datetime

    model_config = ConfigDict(from_attributes=True)


# ═══════════════════════════════════════
# Admin AI Consultant
# ═══════════════════════════════════════

class AdminAIQuery(BaseModel):
    query: str