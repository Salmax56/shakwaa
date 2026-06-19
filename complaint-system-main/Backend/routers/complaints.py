from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

class Complaint(BaseModel):
    title: str
    category: str
    priority: str
    description: str
    is_anonymous: bool
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

complaints_db = []  # مؤقتاً في الميموري

@router.post("/")
def add_complaint(complaint: Complaint):
    item = complaint.dict()
    item["id"] = len(complaints_db) + 1
    item["status"] = "pending"
    complaints_db.append(item)
    return {"message": "تم إرسال الشكوى بنجاح", "id": item["id"]}

@router.get("/")
def get_complaints():
    return complaints_db