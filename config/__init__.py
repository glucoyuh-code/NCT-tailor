"""
Kết nối MySQL bằng PyMySQL (thuần Python, cài được trên Windows/Mac/Linux không cần trình biên dịch).
Django đòi phiên bản mysqlclient ≥ 2.2.1: PyMySQL tương thích API nên khai báo phiên bản đó.

Luôn đăng ký khi PyMySQL đã cài (không phụ thuộc DB_ENGINE, vì file .env được đọc sau,
trong settings.py). Dùng SQLite thì đoạn này không ảnh hưởng gì.
"""

try:
    import pymysql
except ImportError:  # chưa cài PyMySQL: chỉ dùng được SQLite
    pymysql = None

if pymysql is not None:
    pymysql.version_info = (2, 2, 1, "final", 0)
    pymysql.install_as_MySQLdb()
