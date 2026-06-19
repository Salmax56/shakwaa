"""
ai_service.py
=============
الخدمة المركزية للذكاء الاصطناعي الشاملة.
(تم دمج Admin_ai_agent بالكامل هنا للحفاظ على السياق الدقيق والتقارير المفصلة)
"""

import os
import json
import re
from groq import Groq
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_, func
from datetime import datetime, timedelta
from collections import Counter
from typing import Optional
import models

# ─────────────────────────────────────────────────────
# 0. Base Setup (Groq Client)
# ─────────────────────────────────────────────────────
_client: Optional[Groq] = None

def get_client() -> Groq:
    global _client
    if _client is None:
        key = os.getenv("GROQ_API_KEY", "")
        if not key:
            raise ValueError("🚨 [ERROR] GROQ_API_KEY is missing in .env file!")
        _client = Groq(api_key=key)
    return _client

def _call_groq(messages: list, max_tokens: int = 500, temperature: float = 0.3, model: str = "llama-3.1-8b-instant") -> str:
    try:
        res = get_client().chat.completions.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=messages,
        )
        return res.choices[0].message.content.strip()
    except Exception as e:
        print(f"🚨 [Groq API Error]: {e}")
        raise RuntimeError(f"Groq API error: {e}")

# ─────────────────────────────────────────────────────
# 1. Vision Analyzer (تحليل الصور)
# ─────────────────────────────────────────────────────
def analyze_complaint_image(image_url: str, complaint_context: str = "") -> str:
    """تحليل الصورة كما هو في cloudinary_service"""
    VISION_PROMPT = """أنت محلل متخصص في شكاوى المواطنين المصريين.
مهمتك: تحليل الصورة المرفقة مع الشكوى وكتابة وصف تحليلي دقيق يساعد المسؤولين.
اكتب تحليلاً يشمل:
1. ما تُظهره الصورة بوضوح
2. مدى خطورة المشكلة المرئية
3. أي تفاصيل مهمة (أماكن، أرقام، حجم الضرر)
4. توصية مختصرة للجهة المختصة

القواعد:
- اكتب بالعربية الفصحى المبسطة
- 3-4 جمل فقط
- كن دقيقاً وموضوعياً
- لو الصورة مش واضحة أو مش ذات صلة بالشكاوى، قل ذلك
"""
    try:
        context_text = f"سياق الشكوى: {complaint_context}\n\n" if complaint_context else ""
        messages = [
            {"role": "system", "content": VISION_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"{context_text}حلّل الصورة المرفقة:"},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]
            }
        ]
        return _call_groq(messages=messages, model="llama-3.2-11b-vision-preview", max_tokens=300, temperature=0.2)
    except Exception as e:
        print(f"⚠️ [Vision Error]: {e}")
        return "تم رفع الصورة بنجاح. جارٍ المراجعة اليدوية للمحتوى المرئي."


# ─────────────────────────────────────────────────────
# 2. Complaint Analyzer (التوجيه والتلخيص كما في Admin_ai_agent)
# ─────────────────────────────────────────────────────
ANALYZER_PROMPT = """أنت نظام تحليل ذكي متخصص في شكاوى المواطنين المصريين.

مهمتك: تحليل الشكوى في رد JSON واحد يشمل:
1. الوزارة المختصة
2. مستوى الأولوية
3. تلخيص احترافي (يتضمن طبيعة المشكلة، موقعها، حجم الضرر، والمطلوب)

الوزارات المتاحة (استخدم الاسم بالضبط):
- وزارة الصحة والسكان: مستشفى، طبيب، دواء، علاج، إسعاف، صيدلية
- وزارة التربية والتعليم: مدرسة، معلم، فصل، طالب، تعليم، حضانة
- وزارة الداخلية: بطاقة، جواز، رخصة، شهر عقاري، وثيقة، شرطة، معاش
- وزارة الإسكان والمرافق: مياه، صرف صحي، بيارة، بناء مخالف، إسكان
- وزارة النقل: طريق، حفرة، كوبري، أتوبيس، إشارة مرور، مواصلات
- وزارة الاتصالات وتقنية المعلومات: إنترنت، تليفون، شبكة، موبايل
- وزارة البيئة: زبالة، تلوث، مصنع، كلاب، ترعة، قمامة
- وزارة الكهرباء والطاقة: كهرباء، فاتورة، عداد، انقطاع، إنارة

مستويات الأولوية:
- urgent: خطر على الأرواح، انهيار، حريق، إسعاف لم يصل، تلوث حاد
- high: يؤثر على عدد كبير، مشكلة متكررة منذ أسابيع، أطفال متضررون
- normal: مشكلة فردية، تأخير في معاملة، شكوى إدارية عادية

أجب بـ JSON فقط:
{
  "department": "اسم الوزارة بالضبط",
  "department_confident": true,
  "priority": "urgent|high|normal",
  "summary": "التلخيص هنا في 3 جمل...",
  "options": []
}"""

def analyze_complaint(title: str, description: str, category: str, location: str, db: Session) -> dict:
    cat_labels = {"services": "خدمات عامة", "infrastructure": "بنية تحتية", "staff": "إداري", "social": "اجتماعي", "other": "أخرى"}
    user_msg = f"عنوان الشكوى: {title}\nالمحافظة: {location}\nالتصنيف: {cat_labels.get(category, category)}\n\nنص الشكوى:\n{description}"

    try:
        raw = _call_groq([
            {"role": "system", "content": ANALYZER_PROMPT},
            {"role": "user",   "content": user_msg}
        ], max_tokens=400, temperature=0.1)

        raw = re.sub(r"```json|```", "", raw).strip()
        result = json.loads(raw)
    except Exception as e:
        print(f"⚠️ [Analyzer Fallback Triggered]: {e}")
        return _keyword_fallback(title, description, db)

    priority = result.get("priority", "normal")
    ai_summary = result.get("summary", "")
    if not ai_summary or len(ai_summary) < 20:
        words = description.split()
        ai_summary = " ".join(words[:40]) + ("..." if len(words) > 40 else "")

    if result.get("department_confident") and result.get("department"):
        dept = db.query(models.Department).filter(models.Department.name == result["department"]).first()
        if dept:
            return {
                "auto_assigned": True,
                "department_id": dept.id,
                "department_name": dept.name,
                "department_email": getattr(dept, "email", None),
                "priority": priority,
                "ai_summary": ai_summary,
                "options": [],
                "reason": "",
            }

    options = []
    for opt_name in result.get("options", []):
        dept = db.query(models.Department).filter(models.Department.name == opt_name).first()
        if dept:
            options.append({"id": dept.id, "name": dept.name, "email": getattr(dept, "email", None)})

    return {
        "auto_assigned": False,
        "department_id": None,
        "department_name": None,
        "department_email": None,
        "priority": priority,
        "ai_summary": ai_summary,
        "options": options,
        "reason": result.get("reason", "تعذر التحديد التلقائي، يرجى الاختيار"),
    }

def _keyword_fallback(title: str, description: str, db: Session) -> dict:
    text = (title + " " + description).lower()
    mapping = {
        "وزارة الصحة والسكان": ["مستشفى","طبيب","دواء","علاج","إسعاف","وحدة صحية","صيدلية","مريض"],
        "وزارة التربية والتعليم": ["مدرسة","معلم","طالب","فصل","ثانوية","ابتدائي","تعليم","حضانة"],
        "وزارة الداخلية": ["بطاقة","جواز","رخصة","شهر عقاري","وثيقة","شرطة","معاش","تأمين"],
        "وزارة الإسكان والمرافق": ["مياه","صرف صحي","بيارة","بناء مخالف","إسكان","أنابيب"],
        "وزارة النقل": ["طريق","حفرة","كوبري","أتوبيس","إشارة","مواصلات","رصيف"],
        "وزارة الاتصالات وتقنية المعلومات":["إنترنت","نت","تليفون","موبايل","شبكة","اتصالات"],
        "وزارة البيئة": ["زبالة","تلوث","مصنع","كلاب","ترعة","قمامة","دخان"],
        "وزارة الكهرباء والطاقة": ["كهرباء","فاتورة","عداد","انقطاع","تيار","إنارة","عمود"],
    }
    urgent_words = ["إسعاف","حريق","انهيار","قتل","خطر","يموت","طوارئ","غرق","سقوط"]
    priority = "urgent" if any(w in text for w in urgent_words) else "normal"

    scores = {name: sum(1 for kw in kws if kw in text) for name, kws in mapping.items()}
    sorted_depts = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    best_name, best_score = sorted_depts[0]
    
    words = description.split()
    summary = " ".join(words[:40]) + ("..." if len(words) > 40 else "")

    if best_score > 0:
        dept = db.query(models.Department).filter(models.Department.name == best_name).first()
        if dept:
            return {"auto_assigned": True, "department_id": dept.id, "department_name": dept.name, "department_email": getattr(dept, "email", None), "priority": priority, "ai_summary": summary, "options": [], "reason": ""}

    options = []
    for name, _ in sorted_depts[:2]:
        d = db.query(models.Department).filter(models.Department.name == name).first()
        if d:
            options.append({"id": d.id, "name": d.name, "email": getattr(d, "email", None)})

    return {"auto_assigned": False, "department_id": None, "department_name": None, "department_email": None, "priority": priority, "ai_summary": summary, "options": options, "reason": "يرجى تحديد الوزارة المناسبة"}


# ─────────────────────────────────────────────────────
# 3. Similar Solutions (اقتراحات الحلول الذكية)
# ─────────────────────────────────────────────────────
def find_similar_solutions(title: str, description: str, category: str, department_id: int, db: Session, limit: int = 3) -> list:
    solved = db.query(models.Complaint).filter(
        and_(models.Complaint.status == "solved", models.Complaint.department_id == department_id, models.Complaint.category == category)
    ).order_by(desc(models.Complaint.updated_at)).limit(20).all()

    if not solved:
        solved = db.query(models.Complaint).filter(
            and_(models.Complaint.status == "solved", models.Complaint.category == category)
        ).order_by(desc(models.Complaint.updated_at)).limit(10).all()

    if not solved: return []

    try:
        solved_list = "\n".join([f"ID:{c.id} | العنوان: {c.title} | الملخص: {c.ai_summary or c.description[:100]}" for c in solved])
        prompt = """أنت نظام مقارنة شكاوى. مهمتك إيجاد أكثر الشكاوى المحلولة تشابهاً مع الشكوى الجديدة.
رد بـ JSON فقط: {"similar": [{"id": رقم, "reason": "سبب التشابه", "solution_hint": "اقتراح مختصر للحل"}]}
اختر 1-3 شكاوى فقط. لو مفيش تشابه كافٍ، رد بـ {"similar": []}"""
        
        raw = _call_groq([
            {"role": "system", "content": prompt},
            {"role": "user", "content": f"الشكوى الجديدة:\nعنوان: {title}\nوصف: {description[:300]}\n\nالشكاوى المحلولة المتاحة:\n{solved_list}"}
        ], max_tokens=400, temperature=0.2)
        
        raw = raw.replace("```json", "").replace("```", "").strip()
        similar_ids = json.loads(raw).get("similar", [])

        final = []
        for item in similar_ids[:3]:
            c = db.query(models.Complaint).filter(models.Complaint.id == item["id"]).first()
            if c:
                final.append({
                    "id": c.id, "title": c.title, "category": c.category,
                    "solution_hint": item.get("solution_hint", "تم الحل بالتدخل المباشر"),
                    "reason": item.get("reason", "تشابه في طبيعة المشكلة")
                })
        return final
    except:
        return [{"id": c.id, "title": c.title, "category": c.category, "solution_hint": "تم الحل بالتنسيق مع الجهة المختصة", "reason": "نفس التصنيف"} for c in solved[:3]]


# ─────────────────────────────────────────────────────
# 4. Data Report Builder (تقرير لوحة التحكم)
# ─────────────────────────────────────────────────────
def build_data_report(db: Session) -> dict:
    all_c = db.query(models.Complaint).all()
    today = datetime.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)

    total = len(all_c)
    pending = sum(1 for c in all_c if c.status == "pending")
    processing = sum(1 for c in all_c if c.status == "processing")
    solved = sum(1 for c in all_c if c.status == "solved")
    rejected = sum(1 for c in all_c if c.status == "rejected")
    urgent = sum(1 for c in all_c if c.priority == "urgent")
    high = sum(1 for c in all_c if c.priority == "high")

    today_c = [c for c in all_c if c.created_at and c.created_at.date() == today]
    week_c = [c for c in all_c if c.created_at and c.created_at.date() >= week_ago]
    month_c = [c for c in all_c if c.created_at and c.created_at.date() >= month_ago]

    gov_stats = Counter(c.location.name for c in all_c if c.location)
    dept_stats = Counter(c.department.name for c in all_c if c.department)
    cat_stats = Counter(c.category for c in all_c if c.category)

    dept_completion = {}
    for dept_name, total_dept in dept_stats.items():
        solved_dept = sum(1 for c in all_c if c.department and c.department.name == dept_name and c.status == "solved")
        dept_completion[dept_name] = round((solved_dept / total_dept * 100), 1) if total_dept else 0

    monthly = {}
    for i in range(5, -1, -1):
        d = today.replace(day=1) - timedelta(days=i * 30)
        key = d.strftime("%Y-%m")
        monthly[key] = sum(1 for c in all_c if c.created_at and c.created_at.strftime("%Y-%m") == key)

    latest_5 = sorted([c for c in all_c if c.created_at], key=lambda x: x.created_at, reverse=True)[:5]
    most_urgent = [c for c in all_c if c.priority == "urgent" and c.status in ("pending", "processing")][:5]

    return {
        "total": total, "pending": pending, "processing": processing, "solved": solved, "rejected": rejected,
        "urgent": urgent, "high": high, "today": len(today_c), "week": len(week_c), "month": len(month_c),
        "gov_stats": dict(gov_stats.most_common(15)),
        "dept_stats": dict(dept_stats.most_common(10)),
        "cat_stats": dict(cat_stats.most_common(10)),
        "dept_completion": dept_completion,
        "monthly": monthly,
        "report_date": str(today),
        "latest_complaints": [
            {
                "id": c.id, "title": c.title, "location": c.location.name if c.location else "—",
                "dept": c.department.name if c.department else "—", "priority": c.priority, "status": c.status,
                "time": c.created_at.strftime("%Y-%m-%d %H:%M") if c.created_at else "—",
            } for c in latest_5
        ],
        "most_urgent_open": [
            {
                "id": c.id, "title": c.title, "location": c.location.name if c.location else "—",
                "dept": c.department.name if c.department else "—",
                "days_open": (today - c.created_at.date()).days if c.created_at else 0,
            } for c in most_urgent
        ],
    }


# ─────────────────────────────────────────────────────
# 5. Admin Assistant (بالذاكرة الكاملة والتحديث كما كان)
# ─────────────────────────────────────────────────────
_sessions: dict[str, dict] = {}

ADMIN_SYSTEM_PROMPT = """أنت مساعد إداري ذكي لنظام شكاوى المواطنين المصريين.
لديك وصول كامل لبيانات النظام المرفقة في هذه الرسالة.
قدراتك الكاملة:
- الإجابة على أي سؤال عن الشكاوى بالأرقام الحقيقية
- تحليل الاتجاهات والأنماط في البيانات
- مقارنة المحافظات والوزارات
- تتبع آخر الشكاوى وأخطرها
- الإجابة على أسئلة متتالية مترابطة (يتذكر السياق)
- تقديم توصيات بناءً على البيانات

قواعد الرد:
- تحدث بالعربية الفصحى المبسطة دائماً
- استخدم الأرقام الموجودة في التقرير فقط — لا تخمّن
- لو سأل عن "آخر شكوى": اذكر الرقم، العنوان، المحافظة، الجهة، الوقت من قسم "آخر 5 شكاوى"
- لو سأل عن "أخطر شكوى": اذكر الشكاوى العاجلة المفتوحة مع عدد أيام الانتظار
- لو سأل عن محافظة بالاسم: ابحث في gov_stats وأعطه العدد الدقيق
- لو سأل عن وزارة بالاسم: ابحث في dept_stats وأعطه العدد ونسبة الإنجاز
- لو السؤال مترابط مع سؤال سابق: افهم السياق وأجب بناءً عليه
- نظّم ردك بنقاط واضحة لو السؤال معقد
- لو في شكاوى عاجلة مفتوحة أكثر من 7 أيام: نبّه عليها بوضوح
"""

def admin_chat(query: str, session_id: str, db: Session) -> dict:
    if session_id not in _sessions:
        _sessions[session_id] = {"messages": [], "context": {}}

    session = _sessions[session_id]
    report  = build_data_report(db)

    # سياق المحادثة (اللوجيك الدقيق اللي أنت كتبته)
    ctx_parts = []
    ctx = session["context"]
    if ctx.get("last_gov"):   ctx_parts.append(f"آخر محافظة: {ctx['last_gov']}")
    if ctx.get("last_dept"):  ctx_parts.append(f"آخر وزارة: {ctx['last_dept']}")
    if ctx.get("last_topic"): ctx_parts.append(f"الموضوع: {ctx['last_topic']}")
    context_str = ("سياق المحادثة: " + " | ".join(ctx_parts) + "\n\n") if ctx_parts else ""

    latest_str = "\n".join([
        f"  [{c['time']}] #{c['id']} — {c['title']} | {c['location']} | {c['dept']} | أولوية:{c['priority']} | حالة:{c['status']}"
        for c in report["latest_complaints"]
    ]) or "  لا توجد شكاوى"

    urgent_str = "\n".join([
        f"  #{c['id']} — {c['title']} | {c['location']} | {c['dept']} | منذ {c['days_open']} يوم"
        for c in report["most_urgent_open"]
    ]) or "  لا توجد شكاوى عاجلة مفتوحة"

    data_text = f"""
=== تقرير بيانات النظام ({report['report_date']}) ===
الإحصائيات العامة:
- الإجمالي: {report['total']} | انتظار: {report['pending']} | معالجة: {report['processing']} | محلولة: {report['solved']} | مرفوضة: {report['rejected']}
- عاجلة: {report['urgent']} | مرتفعة: {report['high']}
- اليوم: {report['today']} | الأسبوع: {report['week']} | الشهر: {report['month']}

آخر 5 شكاوى وصلت:
{latest_str}

أخطر الشكاوى العاجلة المفتوحة حالياً:
{urgent_str}

أعلى المحافظات في الشكاوى:
{chr(10).join(f"  {g}: {n} شكوى" for g,n in list(report['gov_stats'].items())[:8])}

أعلى الجهات الحكومية:
{chr(10).join(f"  {d}: {n} شكوى | إنجاز {report['dept_completion'].get(d,0)}%" for d,n in list(report['dept_stats'].items())[:8])}

أكثر التصنيفات:
{chr(10).join(f"  {c}: {n}" for c,n in list(report['cat_stats'].items())[:5])}

الشكاوى الشهرية:
{chr(10).join(f"  {m}: {n}" for m,n in report['monthly'].items())}
"""

    full_system = ADMIN_SYSTEM_PROMPT + "\n\n" + context_str + data_text
    history = session["messages"][-12:]

    try:
        completion = get_client().chat.completions.create(
            model="llama-3.1-8b-instant",
            max_tokens=700,
            temperature=0.25,
            messages=[{"role": "system", "content": full_system}] + history + [{"role": "user", "content": query}]
        )
        answer = completion.choices[0].message.content

    except Exception:
        answer = _local_fallback(query, report)

    session["messages"].append({"role": "user", "content": query})
    session["messages"].append({"role": "assistant", "content": answer})
    if len(session["messages"]) > 24:
        session["messages"] = session["messages"][-24:]

    _update_context(query, report, session["context"])

    return {
        "answer": answer,
        "stats": {"total": report["total"], "pending": report["pending"], "solved": report["solved"], "urgent": report["urgent"], "today": report["today"], "week": report["week"]}
    }

def _update_context(query: str, report: dict, context: dict):
    for gov in report["gov_stats"].keys():
        if gov in query:
            context["last_gov"] = gov
            break
    for dept in report["dept_stats"].keys():
        if dept in query or any(w in query for w in dept.split()):
            context["last_dept"] = dept
            break
    if any(w in query for w in ["عاجل","أخطر","خطر"]):
        context["last_topic"] = "الشكاوى العاجلة"
    elif any(w in query for w in ["آخر","أحدث","جديد"]):
        context["last_topic"] = "آخر الشكاوى"
    elif any(w in query for w in ["إنجاز","نسبة","حُل"]):
        context["last_topic"] = "نسب الإنجاز"

def _local_fallback(query: str, report: dict) -> str:
    q = query.lower()
    if any(w in q for w in ["آخر","أحدث","جديد"]):
        latest = report["latest_complaints"]
        if latest:
            c = latest[0]
            return f"آخر شكوى وصلت:\n• رقم #{c['id']}: {c['title']}\n• المحافظة: {c['location']}\n• الجهة: {c['dept']}\n• الوقت: {c['time']}\n• الحالة: {c['status']}"
        return "لا توجد شكاوى مسجلة حتى الآن."

    if any(w in q for w in ["أخطر","عاجل","خطر"]):
        urgent = report["most_urgent_open"]
        if urgent:
            lines = [f"• #{c['id']}: {c['title']} | {c['location']} | منذ {c['days_open']} يوم" for c in urgent]
            return "أخطر الشكاوى العاجلة المفتوحة:\n" + "\n".join(lines)
        return "لا توجد شكاوى عاجلة مفتوحة حالياً."

    if any(w in q for w in ["محافظة","محافظات"]):
        top = list(report["gov_stats"].items())[:5]
        return "أعلى المحافظات:\n" + "\n".join(f"• {g}: {n} شكوى" for g, n in top)

    if any(w in q for w in ["وزارة","قطاع","جهة"]):
        top = list(report["dept_stats"].items())[:5]
        return "أعلى الجهات:\n" + "\n".join(f"• {d}: {n} شكوى (إنجاز {report['dept_completion'].get(d,0)}%)" for d, n in top)

    return f"الإجمالي: {report['total']} | اليوم: {report['today']} | عاجلة: {report['urgent']} | محلولة: {report['solved']}"

def clear_admin_session(session_id: str):
    if session_id in _sessions: del _sessions[session_id]

# ─────────────────────────────────────────────────────
# 6. Citizen Assistant (مساعد المواطن)
# ─────────────────────────────────────────────────────
def citizen_chat(message: str, history: list) -> str:
    system_msg = "أنت مساعد إرشاد للمواطنين. دُلهم فقط على التقديم والمتابعة باختصار مع استخدام أزرار."
    msgs = [{"role": "system", "content": system_msg}]
    for m in (history or [])[-4:]: msgs.append({"role": m["role"], "content": m["content"]})
    msgs.append({"role": "user", "content": message})
    
    try:
        return _call_groq(msgs, max_tokens=250, temperature=0.4)
    except:
        def fallback(text: str) -> str:
            t = text.lower()
            if any(w in t for w in ["شكو","بلاغ","قدم","اشتكي","كيف","أشتكي"]):
                return "لتقديم شكوى:\n1️⃣ أدخل بياناتك والمحافظة\n2️⃣ اكتب تفاصيل المشكلة بوضوح\n3️⃣ اضغط إرسال وستحصل على رقم بلاغ\n[زر:تقديم شكوى:/add-complaint]"
            if any(w in t for w in ["متابعة","تابع","حالة","رقم","استعلام","فين","وين","شكواتي"]):
                return "لمتابعة شكواك:\nأدخل رقم البلاغ الذي وصلك عند التقديم.\n[زر:متابعة شكواي:/list]"
            if any(w in t for w in ["مقترح","اقتراح","فكرة","تطوير"]):
                return "لتقديم مقترح:\nاضغط الزر وشارك فكرتك لتحسين الخدمات.\n[زر:تقديم مقترح:/add-suggestion]"
            return "يمكنني مساعدتك في:\n• تقديم شكوى جديدة\n• متابعة شكوى موجودة\n• تقديم مقترح\nماذا تحتاج؟"
        return fallback(message)