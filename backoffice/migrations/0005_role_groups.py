"""Tạo 3 nhóm vai trò của Admin Panel: Quản lý, Nhân viên cửa hàng, Nhân viên kho."""

from django.db import migrations

GROUPS = ["Quản lý", "Nhân viên cửa hàng", "Nhân viên kho"]


def create(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    for name in GROUPS:
        Group.objects.get_or_create(name=name)


def remove(apps, schema_editor):
    apps.get_model("auth", "Group").objects.filter(name__in=GROUPS, user__isnull=True).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("backoffice", "0004_merge_services"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [migrations.RunPython(create, remove)]
