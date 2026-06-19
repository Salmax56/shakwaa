from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import urllib

# بيانات الاتصال بـ SQL Server (عدل البيانات دي حسب سيرفرك)
SERVER_NAME = "localhost\SQLEXPRESS"  # مثلاً: .\\SQLEXPRESS أو localhost
DATABASE_NAME = "complaints_system"

# بناء جملة الاتصال (Connection String)
# ملاحظة: تأكد من تثبيت مكتبة pyodbc عبر أمر: pip install pyodbc
params = urllib.parse.quote_plus(
    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
    f"SERVER={SERVER_NAME};"
    f"DATABASE={DATABASE_NAME};"
    "Trusted_Connection=yes;" # اجعلها yes لو بتستخدم Windows Authentication وامسح UID و PWD
)

DATABASE_URL = f"mssql+pyodbc:///?odbc_connect={params}"

engine = create_engine(
    DATABASE_URL,
    # حذفنا connect_args لأنها كانت خاصة بـ SQLite فقط
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# التابع الخاص بفتح وإغلاق الجلسة
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()