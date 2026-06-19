from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi import WebSocket, WebSocketDisconnect
import asyncio
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional, List
from passlib.context import CryptContext
from datetime import datetime, timedelta
from pydantic import BaseModel, EmailStr
from jose import JWTError, jwt
import models
import schemas
from DB import engine, get_db, DATABASE_URL
import os
from dotenv import load_dotenv

load_dotenv()

# ═══════════════════════════════════════
# Groq Client Setup & Check
# ═══════════════════════════════════════
groq_key = os.getenv("GROQ_API_KEY", "")
GROQ_OK = bool(groq_key)

# ═══════════════════════════════════════
# AI Service Central Management
# ═══════════════════════════════════════
# قمنا بإلغاء الـ try..except لكي تظهر الأخطاء بوضوح أثناء التطوير ولا يتم كتمها بصمت
from Ai_service import (
    analyze_complaint, 
    admin_chat, 
    citizen_chat, 
    clear_admin_session, 
    build_data_report
)
AI_OK = True

# ═══════════════════════════════════════
# Email — Optional Fallback
# ═══════════════════════════════════════
try:
    from email_service import send_complaint_email
    EMAIL_OK = True
except Exception as e:
    print(f"[WARNING] email_service not loaded: {e}")
    EMAIL_OK = False
    def send_complaint_email(*a, **k): return False

# ═══════════════════════════════════════
# Cloudinary — Optional Fallback
# ═══════════════════════════════════════
try:
    from cloudinary_service import upload_and_analyze, delete_image
    CLOUD_OK = True
except Exception as e:
    print(f"[WARNING] cloudinary_service not loaded: {e}")
    CLOUD_OK = False
    def upload_and_analyze(*a, **k): return {"success": False, "error": "Cloudinary غير مُعدّ"}
    def delete_image(pid): pass

# ═══════════════════════════════════════
# إنشاء الجداول لقاعدة البيانات
# ═══════════════════════════════════════
models.Base.metadata.create_all(bind=engine)

# ═══════════════════════════════════════
# App Initialization & CORS
# ═══════════════════════════════════════
app = FastAPI(title="نظام شكاوى Shakwaa", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ═══════════════════════════════════════
# Auth Helpers & JWT
# ═══════════════════════════════════════
SECRET_KEY        = os.getenv("SECRET_KEY", "shakwaa_dev_secret_2026")
ALGORITHM         = "HS256"
TOKEN_EXPIRE_HOURS = 24
pwd_context       = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme     = OAuth2PasswordBearer(tokenUrl="/auth/login")

def hash_password(p): return pwd_context.hash(p)
def verify_password(plain, hashed): return pwd_context.verify(plain, hashed)

def create_token(user_id: int, role: str) -> str:
    return jwt.encode(
        {"sub": str(user_id), "role": role, "exp": datetime.utcnow() + timedelta(hours=TOKEN_EXPIRE_HOURS)},
        SECRET_KEY, 
        algorithm=ALGORITHM
    )

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        uid = int(payload.get("sub", 0))
        user = db.query(models.User).filter(models.User.id == uid).first()
        if not user or not user.active:
            raise HTTPException(401, "المستخدم غير موجود أو موقوف")
        return user
    except JWTError:
        raise HTTPException(401, "توكن غير صالح أو منتهي")

def require_admin(user: models.User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(403, "هذه العملية للأدمن فقط")
    return user

# ═══════════════════════════════════════
# HEALTH CHECK
# ═══════════════════════════════════════
@app.get("/health", tags=["System"])
def health_check(db: Session = Depends(get_db)):
    db_ok, count = True, 0
    try:
        count = db.query(models.Complaint).count()
    except Exception:
        db_ok = False

    return {
        "status": "healthy" if db_ok else "degraded",
        "components": {
            "database":   {"ok": db_ok, "complaints": count},
            "groq_ai":    {"ok": GROQ_OK, "key": groq_key[:8] + "..." if groq_key else "NOT SET"},
            "cloudinary": {"ok": CLOUD_OK},
            "email":      {"ok": EMAIL_OK},
            "ai_agent":   {"ok": AI_OK},
        }
    }

# ═══════════════════════════════════════
# AUTH ENDPOINTS
# ═══════════════════════════════════════
@app.post("/auth/register", tags=["Auth"])
def register(user: schemas.UserRegister, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(400, "البريد الإلكتروني مسجل بالفعل")
    new = models.User(
        full_name=user.full_name, 
        email=user.email,
        password=hash_password(user.password), 
        role="user"
    )
    db.add(new)
    db.commit()
    db.refresh(new)
    return {"message": "تم إنشاء الحساب", "user_id": new.id}

@app.post("/auth/login", response_model=schemas.LoginResponse, tags=["Auth"])
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form.username).first()
    if not user or not verify_password(form.password, user.password):
        raise HTTPException(401, "بيانات الدخول غير صحيحة")
    if not user.active:
        raise HTTPException(403, "الحساب موقوف")
    return {
        "access_token": create_token(user.id, user.role),
        "role": user.role, 
        "full_name": user.full_name, 
        "user_id": user.id
    }

# ═══════════════════════════════════════
# USERS MANAGEMENT
# ═══════════════════════════════════════
@app.get("/users", response_model=List[schemas.UserResponse], tags=["Users"])
def get_users(db: Session = Depends(get_db), _=Depends(require_admin)):
    return db.query(models.User).all()

@app.post("/users", response_model=schemas.UserResponse, tags=["Users"])
def create_user(data: schemas.UserCreate, db: Session = Depends(get_db), _=Depends(require_admin)):
    if db.query(models.User).filter(models.User.email == data.email).first():
        raise HTTPException(400, "البريد مسجل مسبقاً")
    u = models.User(
        full_name=data.full_name, 
        email=data.email,
        password=hash_password("Welcome@123"), 
        role=data.role, 
        active=True
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    return u

@app.patch("/users/{uid}/toggle", tags=["Users"])
def toggle_user(uid: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    u = db.query(models.User).filter(models.User.id == uid).first()
    if not u: raise HTTPException(404, "المستخدم غير موجود")
    u.active = not u.active
    db.commit()
    return {"active": u.active}

@app.delete("/users/{uid}", tags=["Users"])
def delete_user(uid: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    u = db.query(models.User).filter(models.User.id == uid).first()
    if not u: raise HTTPException(404, "المستخدم غير موجود")
    db.delete(u)
    db.commit()
    return {"message": "تم الحذف"}

# ═══════════════════════════════════════
# LOOKUPS
# ═══════════════════════════════════════
@app.get("/departments", response_model=List[schemas.DepartmentResponse], tags=["Lookups"])
def get_departments(db: Session = Depends(get_db)):
    return db.query(models.Department).all()

@app.get("/locations", response_model=List[schemas.LocationResponse], tags=["Lookups"])
def get_locations(db: Session = Depends(get_db)):
    return db.query(models.Location).all()

# ═══════════════════════════════════════
# COMPLAINTS CORE LOGIC & BACKGROUND TASKS
# ═══════════════════════════════════════
def _bg_process(complaint_id: int, title: str, description: str, category: str, location_name: str, analysis: dict):
    """تحديث الشكوى بنتيجة الـ AI وإرسال البريد الإلكتروني في الخلفية بدون تعطيل المستخدم"""
    from DB import SessionLocal
    db = SessionLocal()
    try:
        c = db.query(models.Complaint).filter(models.Complaint.id == complaint_id).first()
        if not c: return

        if analysis.get("ai_summary") and not c.ai_summary:
            c.ai_summary = analysis["ai_summary"]
        if analysis.get("priority"):
            c.priority = analysis["priority"]
        db.commit()

        if analysis.get("auto_assigned") and analysis.get("department_email"):
            send_complaint_email(
                to_email=analysis["department_email"],
                complaint={
                    "id": complaint_id, "title": title, "category": category,
                    "priority": analysis.get("priority", "normal"),
                    "description": description,
                    "ai_summary":  analysis.get("ai_summary", ""),
                    "is_anonymous": c.is_anonymous,
                    "full_name":   getattr(c, "full_name", None),
                    "phone":       c.phone,
                    "location_name": location_name,
                    "address":     getattr(c, "address", None),
                    "created_at":  c.created_at.strftime("%Y-%m-%d %H:%M") if c.created_at else "",
                },
                similar_solutions=[],
                dept_name=analysis.get("department_name", "")
            )
    except Exception as e:
        print(f"[BG ERROR] complaint #{complaint_id}: {e}")
    finally:
        db.close()


# ═══════════════════════════════════════
# WEBSOCKETS MANAGER (التنبيهات اللحظية)
# ═══════════════════════════════════════
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active_connections.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self.active_connections:
            self.active_connections.remove(ws)

    async def broadcast(self, data: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(data)
            except Exception:
                pass

ws_manager = ConnectionManager()

def notify_websockets(data: dict):
    """دالة مساعدة لإرسال الإشعار من الدوال العادية (Sync) إلى الـ WebSockets (Async)"""
    try:
        loop = asyncio.get_event_loop()
        asyncio.run_coroutine_threadsafe(ws_manager.broadcast(data), loop)
    except Exception as e:
        print("🚨 [WS Error]:", e)

@app.websocket("/ws/admin")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text() # إبقاء الاتصال مفتوحاً
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)

@app.post("/complaints", tags=["Complaints"])
def add_complaint(data: schemas.ComplaintCreate, bg: BackgroundTasks, db: Session = Depends(get_db)):
    location_name = ""
    if data.location_id:
        loc = db.query(models.Location).filter(models.Location.id == data.location_id).first()
        if loc: location_name = loc.name

    # استدعاء دالة تحليل الذكاء الاصطناعي المركزية
    analysis = analyze_complaint(
        title=data.title,
        description=data.description,
        category=data.category,
        location=location_name,
        db=db,
    )

    d = data.model_dump()
    d.pop("priority", None)  # الأولوية تسند ديناميكياً من الـ AI

    if d.get("national_id"):
        try:
            from models import encrypt_field
            d["national_id"] = encrypt_field(d["national_id"])
        except: pass

    d["department_id"] = analysis["department_id"]
    d["priority"]      = analysis.get("priority", "normal")

    c = models.Complaint(**d)
    c.ai_summary = analysis.get("ai_summary")
    db.add(c)
    db.commit()
    db.refresh(c)

    # تشغيل مهام البريد والتحديث في الخلفية لتسريع زمن الاستجابة للمواطن
    bg.add_task(_bg_process, c.id, data.title, data.description, data.category, location_name, analysis)
    # === الكود ده بيتضاف قبل الـ return مباشرة ===
    
    # إرسال تنبيه لحظي عبر WebSockets للوحة التحكم
    notify_websockets({
        "type": "NEW_COMPLAINT",
        "id": c.id,
        "title": c.title,
        "priority": analysis.get("priority", "normal"),
        "gov": location_name or "غير محدد",
        "department": analysis.get("department_name", "غير محدد")
    })

    return {
        "message":  "تمت إضافة الشكوى بنجاح",
        "id":       c.id,
        "routing":  analysis,
    }


@app.get("/complaints", response_model=List[schemas.ComplaintResponse], tags=["Complaints"])
def get_complaints(status: Optional[str]=None, category: Optional[str]=None,
                   priority: Optional[str]=None, location_id: Optional[int]=None,
                   department_id: Optional[int]=None, page: int=1, page_size: int=20,
                   db: Session = Depends(get_db)):
    q = db.query(models.Complaint)
    if status:        q = q.filter(models.Complaint.status == status)
    if category:      q = q.filter(models.Complaint.category == category)
    if priority:      q = q.filter(models.Complaint.priority == priority)
    if location_id:   q = q.filter(models.Complaint.location_id == location_id)
    if department_id: q = q.filter(models.Complaint.department_id == department_id)
    return q.order_by(models.Complaint.created_at.desc()).offset((page-1)*page_size).limit(page_size).all()


@app.get("/complaints/{cid}", response_model=schemas.ComplaintResponse, tags=["Complaints"])
def get_complaint(cid: int, db: Session = Depends(get_db)):
    c = db.query(models.Complaint).filter(models.Complaint.id == cid).first()
    if not c: raise HTTPException(404, "الشكوى غير موجودة")
    return c


@app.patch("/complaints/{cid}/status", tags=["Complaints"])
def update_status(cid: int, data: schemas.ComplaintStatusUpdate, db: Session = Depends(get_db), _=Depends(require_admin)):
    c = db.query(models.Complaint).filter(models.Complaint.id == cid).first()
    if not c: raise HTTPException(404, "الشكوى غير موجودة")
    c.status = data.status
    db.commit()
    return {"status": data.status}


@app.patch("/complaints/{cid}/assign-department", tags=["Complaints"])
def assign_dept(cid: int, department_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    c = db.query(models.Complaint).filter(models.Complaint.id == cid).first()
    if not c: raise HTTPException(404, "الشكوى غير موجودة")
    d = db.query(models.Department).filter(models.Department.id == department_id).first()
    if not d: raise HTTPException(404, "الوزارة غير موجودة")
    c.department_id = department_id
    db.commit()
    return {"message": f"تم تعيين {d.name}"}


@app.delete("/complaints/{cid}", tags=["Complaints"])
def delete_complaint(cid: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    c = db.query(models.Complaint).filter(models.Complaint.id == cid).first()
    if not c: raise HTTPException(404, "الشكوى غير موجودة")
    db.delete(c)
    db.commit()
    return {"message": "تم الحذف"}

# ═══════════════════════════════════════
# ATTACHMENTS IMAGES MANAGEMENT
# ═══════════════════════════════════════
@app.post("/complaints/{cid}/upload", tags=["Attachments"])
async def upload_image(cid: int, file: UploadFile = File(...), db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    c = db.query(models.Complaint).filter(models.Complaint.id == cid).first()
    if not c: raise HTTPException(404, "الشكوى غير موجودة")

    file_bytes = await file.read()
    result = upload_and_analyze(
        file_bytes=file_bytes, 
        file_mime=file.content_type or "image/jpeg",
        complaint_id=cid,
        complaint_context=f"{c.title} — {c.description[:200]}",
        file_name=file.filename or "image"
    )
    if not result.get("success"):
        raise HTTPException(400, result.get("error", "فشل الرفع"))

    # حفظ البيانات بالأسماء الصحيحة التي تتطابق مع الموديل الجديد
    att = models.ComplaintAttachment(
        complaint_id=cid, 
        file_url=result["url"],
        public_id=result.get("public_id"), 
        file_type="image",
        file_name=file.filename, 
        file_size=result.get("size_bytes"),
        width=result.get("width"), 
        height=result.get("height"),
        ai_analysis=result.get("ai_analysis")
    )
    db.add(att)
    db.commit()
    db.refresh(att)
    
    return {"message": "تم الرفع", "id": att.id, "url": result["url"], "ai_analysis": result.get("ai_analysis")}


@app.get("/complaints/{cid}/attachments", tags=["Attachments"])
def get_attachments(cid: int, db: Session = Depends(get_db)):
    return db.query(models.ComplaintAttachment).filter(models.ComplaintAttachment.complaint_id == cid).all()


@app.delete("/attachments/{aid}", tags=["Attachments"])
def delete_attachment(aid: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    a = db.query(models.ComplaintAttachment).filter(models.ComplaintAttachment.id == aid).first()
    if not a: raise HTTPException(404, "المرفق غير موجود")
    db.delete(a)
    db.commit()
    return {"message": "تم الحذف"}

# ═══════════════════════════════════════
# COMMENTS & SUGGESTIONS
# ═══════════════════════════════════════
@app.post("/comments", tags=["Comments"])
def add_comment(data: schemas.CommentCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    c = db.query(models.Complaint).filter(models.Complaint.id == data.complaint_id).first()
    if not c: raise HTTPException(404, "الشكوى غير موجودة")
    comment = models.ComplaintComment(complaint_id=data.complaint_id, user_id=current_user.id, text=data.text)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return {"message": "تم الإضافة", "id": comment.id}


@app.post("/suggestions", tags=["Suggestions"])
def add_suggestion(data: schemas.SuggestionCreate, db: Session = Depends(get_db)):
    s = models.Suggestion(title=data.title, description=data.description)
    db.add(s)
    db.commit()
    db.refresh(s)
    return {"message": "تم الإرسال", "id": s.id}

@app.get("/suggestions", response_model=List[schemas.SuggestionResponse], tags=["Suggestions"])
def get_suggestions(db: Session = Depends(get_db), _=Depends(require_admin)):
    return db.query(models.Suggestion).order_by(models.Suggestion.created_at.desc()).all()

# ═══════════════════════════════════════
# REAL-TIME LIVE DASHBOARD STATS
# ═══════════════════════════════════════
@app.get("/dashboard/stats", tags=["Dashboard"])
def dashboard_stats(department_id: Optional[int]=None, db: Session = Depends(get_db)):
    # جلب التقرير الحي والمفصل من ملف ai_service المركزي مباشرة
    report = build_data_report(db)

    # تصفية جدول العاجلة والخطيرة بناءً على المعطيات
    uq = db.query(models.Complaint).filter(models.Complaint.priority.in_(["urgent", "high"]))
    if department_id:
        uq = uq.filter(models.Complaint.department_id == department_id)

    urgent = [{
        "id":       f"#{c.id}",
        "title":    c.title,
        "sector":   c.department.name if c.department else "غير محدد",
        "gov":      c.location.name   if c.location   else "غير محدد",
        "status":   "عاجل جداً" if c.priority == "urgent" else "مرتفع",
        "time":     c.created_at.strftime("%Y-%m-%d") if c.created_at else "",
        "ai_brief": (c.ai_summary[:60] + "...") if c.ai_summary else "جارٍ التحليل",
    } for c in uq.order_by(models.Complaint.created_at.desc()).limit(10).all()]

    return {**report, "urgent": urgent}

# ═══════════════════════════════════════
# CITIZEN CHATBOT ENDPOINTS
# ═══════════════════════════════════════
class CitizenChatRequest(BaseModel):
    message: str
    history: Optional[list] = []

@app.get("/citizen/chat/test", tags=["Chatbot"])
def test_citizen():
    return {"groq_ok": GROQ_OK, "key_prefix": groq_key[:8] + "..." if groq_key else "NOT SET"}

@app.post("/citizen/chat", tags=["Chatbot"])
def citizen_chat_endpoint(data: CitizenChatRequest):
    answer = citizen_chat(data.message, data.history or [])
    return {"answer": answer}

# ═══════════════════════════════════════
# ADMIN AI CONSULTANT ENDPOINTS
# ═══════════════════════════════════════
class AdminQuery(BaseModel):
    query: str

@app.get("/admin/ai-consultant/test", tags=["Admin AI"])
def test_admin(db: Session = Depends(get_db)):
    try: count = db.query(models.Complaint).count()
    except: count = -1
    return {"groq_ok": GROQ_OK, "ai_agent_ok": AI_OK, "db_count": count}

@app.post("/admin/ai-consultant", tags=["Admin AI"])
def admin_chat_endpoint(data: AdminQuery, session_id: str="default", db: Session = Depends(get_db)):
    return admin_chat(data.query, session_id, db)

@app.delete("/admin/ai-session", tags=["Admin AI"])
def clear_chat_session(session_id: str="default"):
    clear_admin_session(session_id)
    return {"message": "تم المسح"}