"""
Backend MySQL của Django, chỉ nới mức phiên bản tối thiểu để chạy được MySQL 8.0.

Django 6.x đòi MySQL ≥ 8.4 (chỉ là một phép kiểm tra lúc kết nối). Các tính năng Django
dùng đều có từ MySQL 8.0.31 (INTERSECT/EXCEPT, index biểu thức, JSON, CHECK...),
nên máy cài MySQL 8.0.31+ (phổ biến trên Windows/XAMPP) vẫn chạy bình thường.
MariaDB giữ nguyên mức của Django.
"""

from django.db.backends.mysql import base, features
from django.utils.functional import cached_property


class DatabaseFeatures(features.DatabaseFeatures):
    @cached_property
    def minimum_database_version(self):
        if self.connection.mysql_is_mariadb:
            return super().minimum_database_version
        return (8, 0, 31)


class DatabaseWrapper(base.DatabaseWrapper):
    features_class = DatabaseFeatures
