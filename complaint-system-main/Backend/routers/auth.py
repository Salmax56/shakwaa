from fastapi import APIRouter, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends
from pydantic import BaseModel

router = APIRouter()

# مؤقتاً بدون قاعدة بيانات
fake_users = {
    "admin@mail.com": {"password": "admin123", "role": "admin", "full_name": "مسؤول النظام"},
    "user@mail.com":  {"password": "user123",  "role": "user",  "full_name": "المستخدم"},
}

class RegisterData(BaseModel):
    full_name: str
    email: str
    password: str

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = fake_users.get(form_data.username)
    if not user or user["password"] != form_data.password:
        raise HTTPException(status_code=401, detail="بيانات الدخول غير صحيحة")
    
    return {
        "access_token": "token-" + user["role"],  # استبدله بـ JWT لاحقاً
        "role": user["role"],
        "full_name": user["full_name"]
    }

@router.post("/register")
def register(data: RegisterData):
    if data.email in fake_users:
        raise HTTPException(status_code=400, detail="البريد مسجل مسبقاً")
    # هنا تضيفه لقاعدة البيانات
    return {"message": "تم إنشاء الحساب بنجاح"}