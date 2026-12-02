"""Xóa ảnh thử đồ ảo đã quá hạn. Nên chạy định kỳ (cron mỗi 10–15 phút)."""

from django.core.management.base import BaseCommand

from pages import tryon_ai


class Command(BaseCommand):
    help = "Xóa ảnh kết quả thử đồ ảo đã quá hạn (TRYON_TTL_MINUTES)."

    def handle(self, *args, **options):
        removed = tryon_ai.cleanup_expired()
        self.stdout.write(f"Đã xóa {removed} ảnh thử đồ quá hạn.")
