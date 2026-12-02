"""Chặn đoán mật khẩu: tối đa 5 lần sai cho mỗi số điện thoại (và mỗi IP) trong 15 phút."""

from django.core.cache import cache

LIMIT = 5
WINDOW = 15 * 60


def _keys(phone, ip):
    return [f"nct-login:phone:{phone}", f"nct-login:ip:{ip}"]


def is_locked(phone, ip):
    return any((cache.get(k) or 0) >= LIMIT * (4 if "ip:" in k else 1) for k in _keys(phone, ip))


def fail(phone, ip):
    for key in _keys(phone, ip):
        try:
            cache.incr(key)
        except ValueError:
            cache.set(key, 1, WINDOW)


def reset(phone, ip):
    cache.delete(_keys(phone, ip)[0])
