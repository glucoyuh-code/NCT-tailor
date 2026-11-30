import datetime as dt

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape

from .models import Customer, ServiceRequest


def future(days=7):
    return (timezone.localdate() + dt.timedelta(days=days)).isoformat()


CONTACT = {
    "full_name": "Nguyễn Văn An",
    "phone": "0905 123 456",
    "email": "an@example.com",
    "contact_channel": "zalo",
    "consent": "on",
}


class ServicePagesRenderTests(TestCase):
    def test_all_service_pages_render_with_their_own_form(self):
        expectations = {
            "bespoke": ['name="garments"', 'name="has_measurements"', 'name="shoulder"', "Cách tự đo"],
            "rental": ['name="rental_event"', 'name="height"', 'name="weight"', 'name="return_date"'],
            "alterations": ['name="alteration_items"', 'name="alteration_works"', 'name="bought_at_nct"'],
            "personal_tailoring": ['name="consult_focus"', 'name="consult_format"', 'name="has_measurements"'],
            "group_tailoring": ['name="headcount"', 'name="group_type"', 'name="onsite_measure"'],
        }
        for url_name, snippets in expectations.items():
            with self.subTest(url_name):
                response = self.client.get(reverse(url_name))
                self.assertEqual(response.status_code, 200)
                html = response.content.decode()
                self.assertIn('id="service-form"', html)
                self.assertIn('id="dat-dich-vu"', html)
                for snippet in snippets:
                    self.assertIn(snippet, html)

    def test_measurements_only_where_needed(self):
        for url_name in ("alterations", "group_tailoring"):
            html = self.client.get(reverse(url_name)).content.decode()
            self.assertNotIn('name="shoulder"', html)
            self.assertNotIn('name="has_measurements"', html)
        rental = self.client.get(reverse("rental")).content.decode()
        self.assertNotIn('name="shoulder"', rental)

    def test_hub_and_legacy_redirect(self):
        self.assertEqual(self.client.get(reverse("services")).status_code, 200)
        response = self.client.get(reverse("public_service_request") + "?service=corporate")
        self.assertRedirects(response, reverse("group_tailoring") + "#dat-dich-vu", fetch_redirect_response=False)

    def test_appointment_and_home_unchanged(self):
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
        appointment = self.client.get(reverse("appointment"))
        self.assertEqual(appointment.status_code, 200)
        self.assertNotIn('id="service-form"', appointment.content.decode())


class ServiceSubmitTests(TestCase):
    def post(self, url_name, data):
        return self.client.post(reverse(url_name), {**CONTACT, **data})

    def test_bespoke_without_measurements_saves_customer_and_request(self):
        response = self.post("bespoke", {
            "garments": ["suit3", "shirt"],
            "occasion": "wedding",
            "fabric": "wool",
            "preferred_date": future(30),
            "has_measurements": "no",
            "shoulder": "45",  # bị bỏ qua vì khách chọn "chưa có"
            "description": "Ve nhọn, lót lụa",
        })
        self.assertRedirects(response, reverse("public_service_success"), fetch_redirect_response=False)

        req = ServiceRequest.objects.get()
        self.assertEqual(req.service_type, "bespoke")
        self.assertEqual(req.source, "website")
        self.assertEqual(req.status, "pending")
        self.assertEqual(req.submitted_measurements, {})
        self.assertEqual(req.customer.full_name, "Nguyễn Văn An")
        self.assertEqual(req.customer.phone, "0905 123 456")
        details = {d["key"]: d["value"] for d in req.service_details}
        self.assertEqual(details["garments"], "Suit 3 mảnh, Áo sơ mi")
        self.assertEqual(details["occasion"], "Cưới hỏi")
        self.assertEqual(details["contact_channel"], "Zalo")

        success = self.client.get(reverse("public_service_success"))
        self.assertContains(success, req.request_code)
        self.assertContains(success, "May đo Bespoke")
        # Mã chỉ hiển thị một lần.
        self.assertEqual(self.client.get(reverse("public_service_success")).status_code, 302)

    def test_bespoke_with_measurements(self):
        self.post("bespoke", {
            "garments": ["suit2"],
            "has_measurements": "yes",
            "shoulder": "45.5",
            "chest": "98",
            "hip": "",
        })
        req = ServiceRequest.objects.get()
        self.assertEqual(req.submitted_measurements, {"shoulder": "45.5", "chest": "98"})
        self.assertEqual([i["label"] for i in req.measurement_items], ["Rộng vai", "Vòng ngực"])

    def test_bespoke_measurement_yes_but_empty_is_error(self):
        response = self.post("bespoke", {"garments": ["suit2"], "has_measurements": "yes"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hãy nhập ít nhất một số đo")
        self.assertFalse(ServiceRequest.objects.exists())

    def test_bespoke_requires_garment_and_consent(self):
        data = {**CONTACT, "has_measurements": "no"}
        data.pop("consent")
        response = self.client.post(reverse("bespoke"), data)
        self.assertContains(response, "Vui lòng chọn ít nhất một loại trang phục.")
        self.assertContains(response, "Vui lòng xác nhận")
        self.assertFalse(Customer.objects.exists())

    def test_rental_needs_height_weight_and_valid_return(self):
        response = self.post("rental", {
            "product_name": "Cần tư vấn chọn mẫu",
            "rental_event": "wedding",
            "quantity": "1",
            "preferred_date": future(10),
            "return_date": future(5),
        })
        self.assertContains(response, "Cần thông tin này để chọn size.")
        self.assertContains(response, "Ngày hoàn trả phải sau")

        self.post("rental", {
            "product_name": "Cần tư vấn chọn mẫu",
            "rental_event": "gala",
            "quantity": "2",
            "preferred_date": future(10),
            "return_date": future(12),
            "height": "172",
            "weight": "68",
            "usual_size": "M",
        })
        req = ServiceRequest.objects.get()
        self.assertEqual(req.service_type, "rental")
        self.assertEqual(req.product_name, "Cần tư vấn chọn mẫu")
        self.assertEqual(req.submitted_measurements, {"height": "172", "weight": "68"})
        details = {d["key"]: d["value"] for d in req.service_details}
        self.assertEqual(details["usual_size"], "M")
        self.assertEqual(details["quantity"], "2")

    def test_alterations_ignores_measurements(self):
        self.post("alterations", {
            "alteration_items": ["trousers"],
            "alteration_works": ["hem", "waist"],
            "item_count": "2",
            "bought_at_nct": "no",
            "chest": "100",
        })
        req = ServiceRequest.objects.get()
        self.assertEqual(req.service_type, "alteration")
        self.assertEqual(req.submitted_measurements, {})
        details = {d["key"]: d["value"] for d in req.service_details}
        self.assertEqual(details["alteration_works"], "Lên / xuống lai quần, Bóp / nới eo")
        self.assertEqual(details["bought_at_nct"], "Không")

    def test_personal_home_visit_requires_address(self):
        base = {"consult_focus": ["style"], "consult_format": "home", "has_measurements": "no"}
        response = self.post("personal_tailoring", base)
        self.assertContains(response, "Vui lòng nhập địa chỉ")
        self.post("personal_tailoring", {**base, "address": "12 Bạch Đằng, Đà Nẵng"})
        req = ServiceRequest.objects.get()
        self.assertEqual(req.service_type, "personal")
        self.assertEqual(req.customer.address, "12 Bạch Đằng, Đà Nẵng")

    def test_personal_store_visit_drops_address(self):
        self.post("personal_tailoring", {
            "consult_focus": ["fabric"], "consult_format": "store",
            "has_measurements": "no", "address": "không dùng",
        })
        self.assertEqual(ServiceRequest.objects.get().customer.address, "")

    def test_group_request(self):
        base = {
            "group_type": "wedding",
            "headcount": "1",
            "garments": ["suit2"],
            "group_mode": "tailor",
            "preferred_date": future(40),
        }
        response = self.post("group_tailoring", base)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(ServiceRequest.objects.exists())

        response = self.post("group_tailoring", {**base, "headcount": "6", "onsite_measure": "on"})
        self.assertContains(response, "Vui lòng nhập địa chỉ")

        self.post("group_tailoring", {
            **base, "headcount": "6", "onsite_measure": "on",
            "organization": "Đám cưới Minh & An", "address": "Khách sạn ABC",
        })
        req = ServiceRequest.objects.get()
        self.assertEqual(req.service_type, "corporate")
        details = {d["key"]: d["value"] for d in req.service_details}
        self.assertEqual(details["headcount"], "6")
        self.assertEqual(details["onsite_measure"], "Có")
        self.assertEqual(details["organization"], "Đám cưới Minh & An")

    def test_rejects_past_date_bad_phone_and_honeypot(self):
        past = (timezone.localdate() - dt.timedelta(days=1)).isoformat()
        response = self.post("alterations", {
            "alteration_items": ["shirt"], "alteration_works": ["sleeve"],
            "item_count": "1", "bought_at_nct": "yes",
            "preferred_date": past, "phone": "abc",
        })
        self.assertContains(response, "ngày hôm nay hoặc một ngày sắp tới")
        self.assertContains(response, "Số điện thoại chứa ký tự không hợp lệ")

        self.post("alterations", {
            "alteration_items": ["shirt"], "alteration_works": ["sleeve"],
            "item_count": "1", "bought_at_nct": "yes", "website": "spam.example",
        })
        self.assertFalse(ServiceRequest.objects.exists())


class UnifiedFormTests(TestCase):
    """5 form dùng chung một template: 3 phần, dịch vụ tự nhận theo trang."""

    PAGES = {
        "bespoke": "May đo Bespoke",
        "rental": "Thuê Suit & Trang phục",
        "alterations": "Sửa & chỉnh trang phục",
        "personal_tailoring": "Personal Tailoring",
        "group_tailoring": "Group Tailoring",
    }

    def test_three_parts_and_service_from_page(self):
        for url_name, title in self.PAGES.items():
            with self.subTest(url_name):
                html = self.client.get(reverse(url_name)).content.decode()
                start = html.index('id="service-form"')
                form_html = html[start:html.index("</form>", start)]
                self.assertEqual(form_html.count('class="sv-step-block'), 3)
                for heading in ("Thông tin liên hệ", "Thông tin dịch vụ", "Ghi chú & xác nhận"):
                    self.assertIn(heading, form_html)
                self.assertIn(f"Dịch vụ: <strong>{escape(title)}</strong>", form_html)
                self.assertNotIn('name="service_slug"', form_html)
                self.assertNotIn('name="service_type"', form_html)
                self.assertIn('name="csrfmiddlewaretoken"', form_html)
                self.assertIn('name="email"', form_html)
                self.assertIn('name="contact_channel"', form_html)

    def test_rental_keeps_return_date_and_quantity_without_event(self):
        response = self.client.post(reverse("rental"), {
            **CONTACT, "product_name": "Cần tư vấn chọn mẫu", "quantity": "3",
            "preferred_date": future(10), "return_date": future(12),
            "height": "175", "weight": "70",
        })
        self.assertEqual(response.status_code, 302)
        details = {d["key"]: d["value"] for d in ServiceRequest.objects.get().service_details}
        self.assertEqual(details["quantity"], "3")
        self.assertIn("return_date", details)
        self.assertNotIn("rental_event", details)

    def test_group_keeps_headcount_without_group_type(self):
        response = self.client.post(reverse("group_tailoring"), {
            **CONTACT, "headcount": "8", "preferred_date": future(30),
            "garments": ["suit2"], "group_mode": "tailor",
        })
        self.assertEqual(response.status_code, 302)
        req = ServiceRequest.objects.get()
        details = {d["key"]: d["value"] for d in req.service_details}
        self.assertEqual(details["headcount"], "8")
        self.assertEqual(req.preferred_date.isoformat(), future(30))

    def test_error_inside_optional_part_opens_it(self):
        response = self.client.post(reverse("group_tailoring"), {
            **CONTACT, "headcount": "8", "preferred_date": future(30),
            "garments": ["suit2"], "group_mode": "tailor", "onsite_measure": "on",
        })
        self.assertContains(response, '<details class="sv-more" open>')
        self.assertContains(response, "Vui lòng nhập địa chỉ")

    def test_measurements_not_required(self):
        response = self.client.post(reverse("personal_tailoring"), {
            **CONTACT, "consult_focus": ["style"], "consult_format": "store",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ServiceRequest.objects.get().submitted_measurements, {})


class ServicesNavigationTests(TestCase):
    """Trang tổng quan Dịch vụ phải vào được từ giao diện, không cần gõ URL."""

    def test_overview_url_and_legacy_redirect(self):
        self.assertEqual(reverse("services"), "/services/")
        self.assertEqual(self.client.get("/services/").status_code, 200)
        self.assertRedirects(self.client.get("/service-request/"), "/services/", status_code=301)

    def test_links_on_every_page(self):
        overview = f'href="{reverse("services")}"'
        for url in ["/", "/suits/", "/appointment/", "/bespoke/", "/rental/", "/services/"]:
            with self.subTest(url):
                html = self.client.get(url).content.decode()
                header = html[html.index('class="quick"'):html.index("</nav>", html.index('class="quick"'))]
                self.assertNotIn(overview, header)              # header giữ nguyên Suits/Shirts/Weddings
                self.assertIn(overview, html)
                self.assertIn(">Tất cả dịch vụ</a>", html)      # menu + footer
        home = self.client.get("/").content.decode()
        self.assertIn("Xem tất cả dịch vụ", home)

    def test_detail_pages_link_back(self):
        html = self.client.get(reverse("alterations")).content.decode()
        self.assertIn('class="sv-crumbs"', html)
        self.assertIn('sv-switch__link--all', html)

    def test_search_finds_overview(self):
        html = self.client.get("/search/?q=dịch vụ").content.decode()
        self.assertIn(f'href="{reverse("services")}"', html)


class HubQuickFormTests(TestCase):
    def test_hub_renders_sections_and_links(self):
        response = self.client.get(reverse("services"))
        html = response.content.decode()
        self.assertIn('id="dat-nhanh"', html)
        self.assertIn('name="service_slug"', html)
        self.assertIn("Our Services", html)
        for url_name in ("bespoke", "rental", "alterations", "personal_tailoring", "group_tailoring"):
            self.assertIn(f'href="{reverse(url_name)}"', html)
        self.assertIn(f'href="{reverse("appointment")}"', html)

    def test_quick_form_saves_to_chosen_service(self):
        response = self.client.post(reverse("public_service_request"), {
            **CONTACT, "service_slug": "group-tailoring",
            "preferred_date": future(20), "description": "6 bộ phù rể",
        })
        self.assertRedirects(response, reverse("public_service_success"), fetch_redirect_response=False)
        req = ServiceRequest.objects.get()
        self.assertEqual(req.service_type, "corporate")
        self.assertEqual(req.source, "website")
        self.assertEqual(req.customer.phone, "0905 123 456")
        self.assertEqual(req.submitted_measurements, {})
        self.assertEqual(req.service_details[0]["value"], "Form đặt nhanh — trang Dịch vụ")
        self.assertContains(self.client.get(reverse("public_service_success")), "Group Tailoring")

    def test_quick_form_requires_service(self):
        response = self.client.post(reverse("public_service_request"), CONTACT)
        self.assertContains(response, "Vui lòng chọn một dịch vụ.")
        self.assertFalse(Customer.objects.exists())


class AdminPanelTests(TestCase):
    def test_request_shows_in_backoffice(self):
        self.client.post(reverse("rental"), {
            **CONTACT,
            "product_name": "Cần tư vấn chọn mẫu", "rental_event": "wedding",
            "quantity": "1", "preferred_date": future(5), "height": "170", "weight": "65",
        })
        req = ServiceRequest.objects.get()

        # Khách không đăng nhập không xem được Admin Panel.
        self.assertEqual(self.client.get(reverse("backoffice:service_request_list")).status_code, 302)

        staff = get_user_model().objects.create_user("staff", password="x", is_staff=True)
        self.client.force_login(staff)
        listing = self.client.get(reverse("backoffice:service_request_list"))
        self.assertContains(listing, req.request_code)
        detail = self.client.get(reverse("backoffice:service_request_detail", args=[req.pk]))
        self.assertContains(detail, "Chi tiết theo dịch vụ")
        self.assertContains(detail, "Tiệc cưới / phù rể")
        self.assertContains(detail, "Chiều cao")
        customer = self.client.get(reverse("backoffice:customer_detail", args=[req.customer.pk]))
        self.assertEqual(customer.status_code, 200)
