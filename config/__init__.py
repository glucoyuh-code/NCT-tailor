"""
Kết nối MySQL bằng PyMySQL (thuần Python, cài được trên Windows/Mac/Linux không cần trình biên dịch).
Django đòi phiên bản mysqlclient ≥ 2.2.1: PyMySQL tương thích API nên khai báo phiên bản đó.
Chỉ chạy khi DB_ENGINE=mysql.
"""

import os

if os.environ.get("DB_ENGINE", "").strip().lower() == "mysql":
    import pymysql

    pymysql.version_info = (2, 2, 1, "final", 0)
    pymysql.install_as_MySQLdb()
