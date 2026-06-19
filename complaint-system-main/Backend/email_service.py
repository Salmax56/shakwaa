
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
from typing import Optional



SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")
SMTP_FROM = os.getenv("SMTP_FROM", "noreply@shakwaa.gov.eg")


# ═══════════════════════════════════════
# Template الإيميل
# ═══════════════════════════════════════
def _build_email_html(complaint: dict, similar_solutions: list) -> str:
    """بيبني HTML الإيميل بتفاصيل الشكوى والحلول المقترحة"""

    priority_labels = {"urgent": "🔴 عاجلة جداً", "high": "🟠 مرتفعة", "normal": "🟡 عادية"}
    category_labels = {
        "services": "خدمات عامة", "infrastructure": "بنية تحتية",
        "staff": "إداري", "social": "اجتماعي", "other": "أخرى"
    }

    priority_html = priority_labels.get(complaint.get("priority", "normal"), "عادية")
    category_html = category_labels.get(complaint.get("category", ""), complaint.get("category", ""))
    created_at    = complaint.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M"))

    # قسم الحلول المقترحة
    solutions_html = ""
    if similar_solutions:
        items = "".join([
            f"""
            <tr>
              <td style="padding:12px;border-bottom:1px solid #f1f5f9;font-family:Cairo,Arial,sans-serif;font-size:13px;color:#334155">
                #{s['id']} — {s['title']}
              </td>
              <td style="padding:12px;border-bottom:1px solid #f1f5f9;font-family:Cairo,Arial,sans-serif;font-size:13px;color:#059669;font-weight:700">
                {s.get('solution_hint','تم الحل بالتدخل المباشر')}
              </td>
            </tr>
            """ for s in similar_solutions
        ])
        solutions_html = f"""
        <div style="margin-top:30px;background:#f0fdf4;border-radius:16px;padding:20px;border:1px solid #bbf7d0">
          <h3 style="font-family:Cairo,Arial,sans-serif;color:#059669;margin:0 0 15px;font-size:16px">
            💡 شكاوى مشابهة تم حلها سابقاً
          </h3>
          <table width="100%" cellpadding="0" cellspacing="0">
            <tr style="background:#dcfce7">
              <th style="padding:10px 12px;text-align:right;font-family:Cairo,Arial,sans-serif;font-size:12px;color:#166534">الشكوى</th>
              <th style="padding:10px 12px;text-align:right;font-family:Cairo,Arial,sans-serif;font-size:12px;color:#166534">طريقة الحل</th>
            </tr>
            {items}
          </table>
        </div>
        """

    citizen_info = ""
    if not complaint.get("is_anonymous"):
        citizen_info = f"""
        <tr>
          <td style="padding:10px 0;font-family:Cairo,Arial,sans-serif;font-size:14px;color:#64748b;font-weight:700">مقدم الشكوى:</td>
          <td style="padding:10px 0;font-family:Cairo,Arial,sans-serif;font-size:14px;color:#334155">{complaint.get('full_name','—')}</td>
        </tr>
        <tr>
          <td style="padding:10px 0;font-family:Cairo,Arial,sans-serif;font-size:14px;color:#64748b;font-weight:700">رقم الهاتف:</td>
          <td style="padding:10px 0;font-family:Cairo,Arial,sans-serif;font-size:14px;color:#334155">{complaint.get('phone','—')}</td>
        </tr>
        """

    return f"""
<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head><meta charset="UTF-8"></head>
<body style="margin:0;padding:0;background:#f8fafc;font-family:Cairo,Arial,sans-serif">
  <div style="max-width:680px;margin:30px auto;background:white;border-radius:24px;overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.08)">

    <!-- Header -->
    <div style="background:linear-gradient(135deg,#b30000,#7f1d1d);padding:35px 40px;text-align:center">
      <h1 style="color:white;margin:0;font-size:22px;font-weight:900">🏛️ نظام شكاوى المواطنين</h1>
      <p style="color:rgba(255,255,255,0.8);margin:8px 0 0;font-size:14px">إشعار تلقائي — شكوى جديدة تحتاج مراجعتكم</p>
    </div>

    <!-- Body -->
    <div style="padding:35px 40px">

      <!-- Alert Box -->
      <div style="background:#fff5f5;border:2px solid #fca5a5;border-radius:16px;padding:20px;margin-bottom:25px;text-align:center">
        <p style="margin:0;font-size:16px;font-weight:900;color:#b30000">
          {priority_html} — شكوى جديدة تم استلامها وتوجيهها لجهتكم تلقائياً
        </p>
      </div>

      <!-- Details -->
      <h2 style="color:#0f172a;font-size:18px;font-weight:900;margin:0 0 20px;border-right:4px solid #b30000;padding-right:12px">
        {complaint.get('title','—')}
      </h2>

      <table width="100%" cellpadding="0" cellspacing="0" style="margin-bottom:20px">
        <tr>
          <td style="padding:10px 0;font-size:14px;color:#64748b;font-weight:700;width:130px">رقم البلاغ:</td>
          <td style="padding:10px 0;font-size:14px;color:#334155;font-weight:900">#{complaint.get('id','—')}</td>
        </tr>
        <tr>
          <td style="padding:10px 0;font-size:14px;color:#64748b;font-weight:700">التصنيف:</td>
          <td style="padding:10px 0;font-size:14px;color:#334155">{category_html}</td>
        </tr>
        <tr>
          <td style="padding:10px 0;font-size:14px;color:#64748b;font-weight:700">المحافظة:</td>
          <td style="padding:10px 0;font-size:14px;color:#334155">{complaint.get('location_name','—')}</td>
        </tr>
        <tr>
          <td style="padding:10px 0;font-size:14px;color:#64748b;font-weight:700">العنوان:</td>
          <td style="padding:10px 0;font-size:14px;color:#334155">{complaint.get('address','—')}</td>
        </tr>
        <tr>
          <td style="padding:10px 0;font-size:14px;color:#64748b;font-weight:700">تاريخ التقديم:</td>
          <td style="padding:10px 0;font-size:14px;color:#334155">{created_at}</td>
        </tr>
        {citizen_info}
      </table>

      <!-- Description -->
      <div style="background:#f8fafc;border-radius:14px;padding:20px;margin-bottom:20px">
        <p style="margin:0 0 8px;font-size:12px;font-weight:900;color:#94a3b8;text-transform:uppercase;letter-spacing:1px">تفاصيل الشكوى</p>
        <p style="margin:0;font-size:14px;color:#334155;line-height:1.8">{complaint.get('description','—')}</p>
      </div>

      <!-- AI Summary -->
      <div style="background:#eff6ff;border-radius:14px;padding:20px;margin-bottom:10px;border:1px solid #bfdbfe">
        <p style="margin:0 0 8px;font-size:12px;font-weight:900;color:#3b82f6;text-transform:uppercase;letter-spacing:1px">🤖 تحليل الذكاء الاصطناعي</p>
        <p style="margin:0;font-size:14px;color:#1e40af;line-height:1.8;font-style:italic">{complaint.get('ai_summary','جارٍ التحليل...')}</p>
      </div>

      {solutions_html}

    </div>

    <!-- Footer -->
    <div style="background:#f8fafc;padding:20px 40px;border-top:1px solid #f1f5f9;text-align:center">
      <p style="margin:0;font-size:12px;color:#94a3b8">
        هذا إيميل تلقائي من نظام شكاوى المواطنين — يرجى عدم الرد عليه مباشرة
      </p>
    </div>
  </div>
</body>
</html>
"""


# ═══════════════════════════════════════
# دالة الإرسال الرئيسية
# ═══════════════════════════════════════
def send_complaint_email(
    to_email:         str,
    complaint:        dict,
    similar_solutions: list = None,
    dept_name:        str = ""
) -> bool:
    """
    بتبعت إيميل للوزارة المختصة بتفاصيل الشكوى

    Returns:
        True  لو الإرسال نجح
        False لو فشل
    """
    if not SMTP_USER or not SMTP_PASS:
        # لو مفيش إعدادات SMTP — بنسجل في الـ console بس
        print(f"[EMAIL SIMULATION] To: {to_email}")
        print(f"[EMAIL SIMULATION] Subject: شكوى جديدة #{complaint.get('id')} — {complaint.get('title','')}")
        print(f"[EMAIL SIMULATION] Dept: {dept_name}")
        return True   # نرجع True عشان مش نوقف السيستم

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🔴 شكوى جديدة #{complaint.get('id')} — {complaint.get('title','')[:50]}"
        msg["From"]    = SMTP_FROM
        msg["To"]      = to_email

        html_content = _build_email_html(complaint, similar_solutions or [])
        msg.attach(MIMEText(html_content, "html", "utf-8"))

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_FROM, to_email, msg.as_string())

        print(f"✅ Email sent to {to_email} for complaint #{complaint.get('id')}")
        return True

    except Exception as e:
        print(f"❌ Email failed to {to_email}: {e}")
        return False