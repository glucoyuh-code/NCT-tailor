"""
Tìm kiếm trên website (/search/ và ô tìm kiếm ở header).

Tìm trong: sản phẩm đang hiển thị (tên, mô tả, màu, danh mục), danh mục, 3 dịch vụ
và các trang của website. Không phân biệt hoa thường và dấu: "so mi" = "sơ mi".
Mọi từ khóa phải xuất hiện (AND); kết quả khớp ở tên được xếp trước.
"""

from django.urls import reverse

from support.chatbot import normalize

# Các trang của website: (tên hiển thị, url name, mô tả, từ khóa thêm)
PAGES = [
    ("Tất cả dịch vụ", "services", "May đo cá nhân, may đo theo nhóm, chỉnh sửa & hậu mãi. Đặt dịch vụ online.", "dich vu service"),
    ("May đo cá nhân & Bespoke", "personal_tailoring", "May theo số đo riêng; Bespoke là phương pháp may đo cao cấp.", "bespoke personal tailoring may do vest suit rap"),
    ("May đo theo nhóm", "group_tailoring", "Đồng phục, phù rể, doanh nghiệp, sự kiện — đo riêng từng người.", "group dong phuc phu re cong ty doanh nghiep su kien"),
    ("Chỉnh sửa & hậu mãi", "alterations", "Lên lai, bóp eo, chỉnh vai, thay lót, là hơi phục hồi phom.", "sua do alteration len lai bop eo bao hanh hau mai"),
    ("Đặt lịch hẹn", "appointment", "Đặt lịch tư vấn và đo may tại cửa hàng.", "dat lich hen booking do so do thu do"),
    ("Theo dõi đơn hàng", "track_order", "Tra cứu đơn mua online bằng mã OD và số điện thoại.", "tra cuu don hang order tracking"),
    ("Hỗ trợ khách hàng", "support", "Gửi câu hỏi về đơn hàng, lịch hẹn, may đo, chỉnh sửa.", "ho tro lien he khieu nai support"),
    ("Giỏ hàng", "cart", "Sản phẩm bạn đã chọn mua online.", "gio hang cart mua online"),
    ("Tài khoản của tôi", "account", "Đăng nhập, xem đơn hàng, lịch hẹn và số đo.", "tai khoan dang nhap dang ky account"),
    ("Thử đồ ảo", "virtual_try_on", "Xem minh họa trang phục trước khi đến tiệm.", "thu do ao try on ai"),
    ("Về NCT Tailor", "atelier", "Cửa hàng may đo tại 334 Hải Phòng, Đà Nẵng.", "ve chung toi atelier gioi thieu"),
    ("Liên hệ", "contact", "Địa chỉ 334 Hải Phòng, Đà Nẵng.", "lien he dia chi contact"),
    ("Quy trình may đo", "process", "Trò chuyện, đo, chọn vải, thử đồ.", "quy trinh process"),
    ("Chất liệu vải", "fabrics", "Len, linen, cotton cho từng mùa.", "chat lieu vai wool linen cotton fabric"),
    ("Bộ sưu tập", "collections", "Các bộ sưu tập của NCT Tailor.", "bo suu tap collection"),
    ("Câu hỏi thường gặp", "faqs", "Giải đáp trước khi đặt lịch.", "cau hoi faq"),
    ("Chính sách & hướng dẫn", "policies", "Lịch hẹn, đặt cọc, chỉnh sửa.", "chinh sach huong dan policy"),
    ("Tin tức & Blog", "journal", "Tin từ xưởng may.", "tin tuc blog journal"),
]

MAX_PRODUCTS = 24


def _matches(tokens, haystack):
    return all(t in haystack for t in tokens)


def search(query):
    """Trả về {"products": [...], "pages": [...]} cho từ khóa đã nhập."""
    from catalog.models import Category, Product

    tokens = normalize(query).split()[:8]
    if not tokens:
        return {"products": [], "pages": []}

    products = []
    for p in Product.objects.published().select_related("category").prefetch_related("colors", "images"):
        name = normalize(p.name)
        colors = " ".join(normalize(c.name + " " + c.group) for c in p.colors.all())
        haystack = " ".join([name, normalize(p.description), colors, normalize(p.category.name), p.category.slug, p.slug.replace("-", " ")])
        if _matches(tokens, haystack):
            image = next(iter(p.images.all()), None)
            products.append({
                "name": p.name, "url": p.get_absolute_url(), "price": p.price, "category": p.category.name,
                "image": image.url if image else "", "alt": image.alt if image else "",
                "rank": 0 if _matches(tokens, name) else 1,
            })
    products.sort(key=lambda x: x["rank"])

    pages = []
    for c in Category.objects.filter(is_visible=True):
        if _matches(tokens, normalize(c.name + " " + c.description) + " " + c.slug):
            pages.append({"name": c.name, "url": c.get_absolute_url(), "blurb": "Danh mục sản phẩm", "rank": 0})
    for name, url_name, blurb, extra in PAGES:
        haystack = normalize(f"{name} {blurb}") + " " + extra
        if _matches(tokens, haystack):
            pages.append({"name": name, "url": reverse(url_name), "blurb": blurb,
                          "rank": 0 if _matches(tokens, normalize(name)) else 1})
    pages.sort(key=lambda x: x["rank"])
    return {"products": products[:MAX_PRODUCTS], "pages": pages}
