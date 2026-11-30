"""
Tinh gọn dịch vụ còn 3 loại: May đo cá nhân (gộp Bespoke), May đo theo nhóm,
Chỉnh sửa & hậu mãi. Yêu cầu Bespoke cũ chuyển thành May đo cá nhân.
Yêu cầu thuê cũ giữ nguyên (hiển thị "Thuê trang phục (đã ngừng)").
"""

from django.db import migrations, models


def merge_bespoke(apps, schema_editor):
    ServiceRequest = apps.get_model("backoffice", "ServiceRequest")
    ServiceRequest.objects.filter(service_type="bespoke").update(service_type="personal")


def split_back(apps, schema_editor):
    # Không phân biệt được Bespoke cũ với May đo cá nhân sau khi gộp.
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("backoffice", "0003_servicerequest_service_details"),
    ]

    operations = [
        migrations.RunPython(merge_bespoke, split_back),
        migrations.AlterField(
            model_name="servicerequest",
            name="service_type",
            field=models.CharField(
                choices=[
                    ("personal", "May đo cá nhân"),
                    ("corporate", "May đo theo nhóm"),
                    ("alteration", "Chỉnh sửa & hậu mãi"),
                    ("other", "Dịch vụ khác"),
                    ("rental", "Thuê trang phục (đã ngừng)"),
                ],
                max_length=30,
                verbose_name="Loại dịch vụ",
            ),
        ),
    ]
