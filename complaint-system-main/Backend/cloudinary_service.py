"""
cloudinary_service.py
=====================
خدمة رفع الصور على Cloudinary + استدعاء التحليل من ai_service
"""

import cloudinary
import cloudinary.uploader
import cloudinary.api
import os

# استدعاء دالة تحليل الصور المركزية من ملف الذكاء الاصطناعي
from Ai_service import analyze_complaint_image

# ─────────────────────────────────────────
# إعداد Cloudinary
# ─────────────────────────────────────────
cloudinary.config(
    cloud_name  = os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key     = os.getenv("CLOUDINARY_API_KEY"),
    api_secret  = os.getenv("CLOUDINARY_API_SECRET"),
    secure      = True
)

# ─────────────────────────────────────────
# أنواع الملفات المسموح بها
# ─────────────────────────────────────────
ALLOWED_MIME_TYPES = {
    "image/jpeg", "image/jpg", "image/png",
    "image/gif", "image/webp", "image/bmp"
}
MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

# ═══════════════════════════════════════════
# PART 1 — رفع الصورة على Cloudinary
# ═══════════════════════════════════════════

def upload_image(
    file_bytes:     bytes,
    file_mime:      str,
    complaint_id:   int,
    file_name:      str = "image"
) -> dict:
    """
    يرفع الصورة على Cloudinary مع تطبيق الحماية والضغط
    """
    # ── التحقق من النوع ──
    if file_mime not in ALLOWED_MIME_TYPES:
        return {
            "success": False,
            "error":   f"نوع الملف غير مدعوم. المسموح به: JPEG, PNG, GIF, WEBP"
        }

    # ── التحقق من الحجم ──
    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        return {
            "success": False,
            "error":   f"حجم الصورة كبير جداً — الحد الأقصى {MAX_FILE_SIZE_MB}MB"
        }

    try:
        # رفع على Cloudinary في مجلد منظم
        folder = f"shakwaa/complaints/{complaint_id}"
        result = cloudinary.uploader.upload(
            file_bytes,
            folder          = folder,
            resource_type   = "image",
            quality         = "auto:good",   # ضغط تلقائي ذكي
            fetch_format    = "auto",        # يحول لـ WebP تلقائياً
            transformation  = [
                {"width": 1920, "height": 1080, "crop": "limit"}  # حد أقصى للأبعاد
            ],
            tags            = [f"complaint_{complaint_id}", "shakwaa"],
        )

        return {
            "success":    True,
            "url":        result["secure_url"],
            "public_id":  result["public_id"],
            "width":      result.get("width", 0),
            "height":     result.get("height", 0),
            "format":     result.get("format", ""),
            "size_bytes": result.get("bytes", 0),
            "error":      None
        }

    except Exception as e:
        print(f"🚨 [Cloudinary Upload Error]: {e}")
        return {
            "success": False,
            "error":   f"فشل رفع الصورة: {str(e)}"
        }

def delete_image(public_id: str) -> bool:
    """حذف صورة من Cloudinary"""
    try:
        cloudinary.uploader.destroy(public_id)
        return True
    except Exception as e:
        print(f"🚨 [Cloudinary Delete Error]: {e}")
        return False

# ═══════════════════════════════════════════
# PART 2 — دالة الرفع والتحليل المدمجة
# ═══════════════════════════════════════════

def upload_and_analyze(
    file_bytes:         bytes,
    file_mime:          str,
    complaint_id:       int,
    complaint_context:  str = "",
    file_name:          str = "image"
) -> dict:
    """
    دالة شاملة — ترفع الصورة وتستدعي الذكاء الاصطناعي لتحليلها
    """
    # 1. رفع الصورة
    upload_result = upload_image(file_bytes, file_mime, complaint_id, file_name)

    if not upload_result["success"]:
        return upload_result

    # 2. تحليل الصورة بواسطة ai_service
    ai_analysis = analyze_complaint_image(
        image_url         = upload_result["url"],
        complaint_context = complaint_context
    )

    return {
        **upload_result,
        "ai_analysis": ai_analysis
    }