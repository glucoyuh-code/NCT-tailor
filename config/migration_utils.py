"""Hàm dùng trong migration: mã hóa lại dữ liệu cũ (chữ thường) và tính chỉ mục SĐT."""


def reencrypt(app_label, model_name, fields, slot_key=False):
    """
    Trả về hàm cho migrations.RunPython: đọc từng dòng (dữ liệu cũ chưa mã hóa vẫn đọc được)
    rồi lưu lại → các trường mã hóa được ghi dạng AES-256, phone_index được tính.
    """

    def run(apps, schema_editor):
        Model = apps.get_model(app_label, model_name)
        names = list(fields)
        for obj in Model.objects.all().iterator():
            if slot_key:
                obj.slot_key = None if obj.status == "cancelled" else f"{obj.date:%Y-%m-%d} {obj.time}"
            obj.save(update_fields=names + (["slot_key"] if slot_key else []))

    return run


def noop(apps, schema_editor):
    pass
