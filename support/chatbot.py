"""
Trợ lý tự động NCT Tailor (chatbot theo luật).

Câu hỏi bộ luật không hiểu được chuyển cho Gemini (support/ai_chat.py) nếu đã cấu hình GEMINI_API_KEY.

Chỉ trả lời từ dữ liệu thật của website: 3 dịch vụ, địa chỉ cửa hàng,
sản phẩm & giá đang hiển thị, trạng thái đơn mua online (mã OD + SĐT).
Câu hỏi ngoài phạm vi → gợi ý gặp nhân viên (tạo yêu cầu hỗ trợ kèm đoạn chat).
Không tự bịa số điện thoại, giá, thời gian may hay chính sách chưa công bố.
"""

import re
import unicodedata

from django.urls import reverse

MAX_MESSAGE = 500
MAX_TURNS = 60          # số tin nhắn tối đa mỗi phiên trò chuyện
SESSION_KEY = "nct_chat"

SUGGESTIONS = ["Dịch vụ của NCT", "Đặt lịch hẹn", "Tra cứu đơn hàng", "Gặp nhân viên"]
# Gợi ý khi khách mở chatbot từ trang chi tiết sản phẩm
PRODUCT_SUGGESTIONS = ["Giá sản phẩm này?", "Còn size nào?", "Phối đồ thế nào?", "Gặp nhân viên"]


def normalize(text):
    text = (text or "").lower().replace("đ", "d")
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", text)).strip()


def _has(text, *phrases):
    return any(re.search(rf"\b{re.escape(p)}\b", text) for p in phrases)


def _link(label, name, *args):
    return {"label": label, "url": reverse(name, args=args)}


def _answer(reply, links=None, suggestions=None, handoff=False):
    return {"reply": reply, "links": links or [], "suggestions": suggestions if suggestions is not None else SUGGESTIONS,
            "handoff": handoff}


def _store():
    from pages.models import SiteSettings
    return SiteSettings.load().as_store()


def _order_status(code_digits, phone_digits):
    from shop.forms import normalize_phone
    from shop.models import OnlineOrder

    order = OnlineOrder.objects.filter(pk=int(code_digits)).first()
    if order is None or normalize_phone(order.phone)[-9:] != phone_digits[-9:]:
        return _answer(
            "Mình chưa tìm thấy đơn khớp với mã và số điện thoại này. Bạn kiểm tra lại giúp mình, "
            "hoặc để lại thông tin để nhân viên hỗ trợ nhé.",
            [_link("Trang theo dõi đơn hàng", "track_order")], ["Gặp nhân viên"],
        )
    text = f"Đơn {order.code}: {order.get_status_display()} · {order.get_payment_status_display()}."
    if order.status == "cancelled" and order.cancel_reason:
        text += f" Lý do hủy: {order.cancel_reason}."
    return _answer(text, [_link("Xem chi tiết đơn", "track_order")])


def _product_answer(text):
    from catalog.models import Product

    words = {w for w in text.split() if len(w) >= 3} - {"gia", "bao", "nhieu", "suit", "vest", "tien", "mau", "cua"}
    if not words:
        return None
    best, best_score = None, 0
    for product in Product.objects.published().select_related("category"):
        name = set(normalize(product.name).split())
        score = len(words & name)
        if score > best_score:
            best, best_score = product, score
    if best is None or best_score < 2:
        return None
    return _price_answer(best)


def _price_answer(product):
    from pages.templatetags.humanize_vnd import vnd

    if product.price:
        reply = f"{product.name}: {vnd(product.price)}."
        reply += " Sản phẩm này đặt mua online được." if product.can_buy_online else " Vui lòng đặt lịch để thử và may đo tại tiệm."
    else:
        reply = f"{product.name}: giá được tư vấn trực tiếp tại tiệm (may đo theo số đo)."
    return _answer(reply, [{"label": "Xem sản phẩm", "url": product.get_absolute_url()}, _link("Đặt lịch hẹn", "appointment")])


def _stock_answer(product):
    stock = product.stock_data
    if product.size_type == "one_size":
        if isinstance(stock, int):
            reply = f"{product.name}: còn {stock} sản phẩm." if stock else f"{product.name}: hiện đã hết hàng."
        else:
            reply = f"{product.name}: tình trạng hàng sẽ được nhân viên xác nhận khi bạn đặt."
    elif isinstance(stock, dict):
        sizes = [f"{sz} (còn {stock[sz]})" for sz in product.sizes if stock.get(sz)]
        reply = (f"{product.name} hiện còn size: {', '.join(sizes)}." if sizes else f"{product.name}: các size may sẵn đã hết.")
        reply += " Bạn cũng có thể đặt may đo theo số đo riêng tại tiệm."
    else:
        reply = (f"{product.name} có các size {', '.join(product.sizes)}. Tình trạng còn hàng được nhân viên xác nhận khi đặt; "
                 "bạn cũng có thể may đo theo số đo riêng.")
    return _answer(reply, [_link("Đặt lịch hẹn", "appointment")], PRODUCT_SUGGESTIONS)


def reply_to(message, state, product=None):
    """
    Trả lời một tin nhắn. state: dict lưu trong session (ví dụ mã đơn đang chờ SĐT).
    product: catalog.Product khách đang xem (khi mở chatbot từ trang chi tiết), hoặc None.
    """
    text = normalize(message)
    order_match = re.search(r"\bod\s*0*(\d{1,7})\b", text)

    # --- tra cứu đơn mua online
    if order_match or state.get("pending_order"):
        code = order_match.group(1) if order_match else state.get("pending_order")
        phone = re.search(r"(?:\+?84|0)\d{8,10}", re.sub(r"[ .\-()]", "", message or ""))
        if phone:
            state.pop("pending_order", None)
            return _order_status(code, re.sub(r"\D", "", phone.group(0)))
        if order_match:
            state["pending_order"] = code
            return _answer(f"Bạn cho mình số điện thoại đã dùng khi đặt đơn OD{int(code):05d} nhé.", suggestions=[])
        state.pop("pending_order", None)

    if not text:
        return _answer("Bạn cần NCT Tailor hỗ trợ gì ạ?")

    if _has(text, "nhan vien", "nguoi that", "tu van vien", "khieu nai", "gap nguoi", "lien he nhan vien", "goi lai"):
        return _answer("Bạn để lại họ tên và số điện thoại, nhân viên NCT Tailor sẽ liên hệ lại. "
                       "Đoạn trò chuyện này sẽ được gửi kèm để bạn không phải kể lại.", suggestions=[], handoff=True)

    if _has(text, "thue", "cho thue", "rental"):
        return _answer("NCT Tailor không cung cấp dịch vụ cho thuê trang phục. Tiệm có 3 dịch vụ: "
                       "May đo cá nhân (gồm Bespoke), May đo theo nhóm và Chỉnh sửa & hậu mãi.",
                       [_link("Xem dịch vụ", "services")])

    if _has(text, "tra cuu", "theo doi don", "don hang", "don cua toi", "kiem tra don", "trang thai don"):
        return _answer("Bạn mở trang Theo dõi đơn hàng và nhập mã đơn (OD… hoặc DH…) hoặc số điện thoại đặt hàng để xem trạng thái, "
                       "tiến độ đơn may. Hoặc gửi mã đơn online kèm số điện thoại ở đây, mình kiểm tra giúp.",
                       [_link("Trang theo dõi đơn hàng", "track_order")], ["Gặp nhân viên"])

    if _has(text, "bespoke"):
        return _answer("Bespoke là phương pháp may đo cao cấp nhất trong dịch vụ May đo cá nhân: thợ cả dựng rập giấy "
                       "riêng, may lược và thử qua nhiều buổi.", [_link("May đo cá nhân & Bespoke", "personal_tailoring")])

    if _has(text, "nhom", "dong phuc", "phu re", "doanh nghiep", "cong ty"):
        return _answer("May đo theo nhóm: trang phục đồng bộ cho phù rể, doanh nghiệp, sự kiện — từ 2 người, "
                       "mỗi người được đo riêng.", [_link("May đo theo nhóm", "group_tailoring")])

    if _has(text, "sua", "chinh sua", "len lai", "bop eo", "hau mai", "bao hanh", "thay khuy", "thay lot", "la hoi"):
        return _answer("Chỉnh sửa & hậu mãi: lên lai, bóp eo, chỉnh vai, thay lót, là hơi… nhận cả đồ không may tại NCT. "
                       "Chi phí được báo sau khi thợ kiểm tra món đồ.", [_link("Chỉnh sửa & hậu mãi", "alterations")])

    if _has(text, "dich vu", "lam gi", "cung cap"):
        return _answer("NCT Tailor có 3 dịch vụ chính:\n1. May đo cá nhân (gồm phương pháp Bespoke)\n"
                       "2. May đo theo nhóm\n3. Chỉnh sửa & hậu mãi",
                       [_link("May đo cá nhân", "personal_tailoring"), _link("May đo theo nhóm", "group_tailoring"),
                        _link("Chỉnh sửa & hậu mãi", "alterations")])

    if _has(text, "dat lich", "lich hen", "hen", "booking", "do so do", "den tiem", "thu do"):
        return _answer("Bạn đặt lịch tư vấn và đo may tại tiệm ngay trên website: chọn ngày, khung giờ và nội dung buổi hẹn.",
                       [_link("Đặt lịch hẹn", "appointment")])

    if _has(text, "so dien thoai", "hotline", "zalo", "email", "sdt"):
        store = _store()
        if store["phone"] or store["email"]:
            parts = [f"Điện thoại: {store['phone']}" if store["phone"] else "", f"Email: {store['email']}" if store["email"] else ""]
            return _answer(" · ".join(p for p in parts if p) + ".", [_link("Hỗ trợ khách hàng", "support")])
        return _answer("Số điện thoại và email của tiệm sẽ được cập nhật sớm. Bạn có thể để lại thông tin, "
                       "nhân viên sẽ gọi lại.", [_link("Hỗ trợ khách hàng", "support")], ["Gặp nhân viên"])

    if _has(text, "dia chi", "o dau", "cua hang", "tiem", "gio mo cua", "mo cua", "may gio", "ban do"):
        store = _store()
        hours = f" Giờ mở cửa: {store['hours']}." if store["hours"] else ""
        return _answer(f"{store['name']}: {store['street']}, {store['city']}. {store['visits']}.{hours} "
                       "Bạn đặt lịch trước để thợ chuẩn bị nhé.", [_link("Đặt lịch hẹn", "appointment"), _link("Hỗ trợ khách hàng", "support")])

    if product is not None and _has(text, "con hang", "het hang", "con size", "size nao", "co size", "kich co", "ton kho"):
        return _stock_answer(product)

    if _has(text, "gia", "bao nhieu", "chi phi", "bang gia"):
        found = _product_answer(text)
        if found:
            return found
        if product is not None:
            return _price_answer(product)
        return _answer("Với may đo, giá phụ thuộc vải và kiểu dáng nên được báo sau buổi tư vấn. Sản phẩm đã có giá sẽ hiển thị "
                       "ngay trên trang sản phẩm. Bạn nhắn tên sản phẩm để mình xem giúp nhé.",
                       [_link("Xem sản phẩm", "suits"), _link("Đặt lịch hẹn", "appointment")])

    if _has(text, "mua online", "gio hang", "giao hang", "ship", "thanh toan", "chuyen khoan", "cod"):
        return _answer("Sản phẩm có nút “Thêm vào giỏ” thì đặt online được. Sau khi đặt, nhân viên gọi xác nhận, báo phí giao "
                       "hàng (nếu có) và hướng dẫn thanh toán — thanh toán khi nhận hàng hoặc chuyển khoản.",
                       [_link("Giỏ hàng", "cart")])

    found = _product_answer(text)
    if found:
        return found

    if _has(text, "xin chao", "chao", "hello", "hi", "alo"):
        return _answer("Xin chào! Mình là trợ lý tự động của NCT Tailor. Mình có thể giới thiệu dịch vụ, hướng dẫn đặt lịch, "
                       "tra cứu đơn mua online hoặc chuyển bạn tới nhân viên.")

    if _has(text, "cam on", "thanks", "thank"):
        return _answer("Cảm ơn bạn đã liên hệ NCT Tailor!")

    answer = _answer("Mình chưa hiểu rõ câu hỏi này. Bạn chọn một chủ đề bên dưới, hoặc để lại thông tin để nhân viên hỗ trợ trực tiếp.",
                     suggestions=SUGGESTIONS)
    answer["fallback"] = True  # views.chat_api có thể nhờ Gemini trả lời thay (support/ai_chat.py)
    return answer
