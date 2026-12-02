"""Thử nhanh chatbot Gemini từ terminal: py manage.py chat_ai_test "đi cưới nên mặc gì" """

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from support import ai_chat


class Command(BaseCommand):
    help = "Gửi một câu hỏi tới chatbot Gemini để kiểm tra API key và mô hình."

    def add_arguments(self, parser):
        parser.add_argument("question", nargs="?", default="Đi đám cưới buổi tối nên mặc suit màu gì?")

    def handle(self, *args, **opts):
        if not ai_chat.api_key():
            raise CommandError("Chưa đặt biến môi trường GEMINI_API_KEY.")
        self.stdout.write(f"Mô hình: {settings.GEMINI_CHAT_MODEL}")
        answer = ai_chat.ask(opts["question"], [])
        if answer is None:
            raise CommandError("Gemini không trả lời được — xem dòng cảnh báo phía trên (mã lỗi HTTP).")
        self.stdout.write(answer["reply"])
        for link in answer["links"]:
            self.stdout.write(f"  → {link['label']}: {link['url']}")
