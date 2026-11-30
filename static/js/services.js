/*
  Đặt dịch vụ Online — hành vi của form trên 3 trang dịch vụ.
  - data-depends="ten_truong:gia_tri": chỉ hiện khối khi trường điều khiển có giá trị đó
    (ví dụ số đo chỉ hiện khi khách chọn "Tôi đã có số đo"). Ô bị ẩn được tắt để không gửi đi.
  - Kiểm tra nhanh các ô bắt buộc trước khi gửi, báo lỗi ngay dưới ô.
  - Nút gửi hiện trạng thái "Đang gửi…"; nút nổi trên điện thoại khi form chưa trong màn hình.
  Máy chủ vẫn kiểm tra lại toàn bộ (backoffice/public_forms.py).
*/
(function () {
  "use strict";

  var form = document.getElementById("service-form");
  if (!form) return;

  // ------------------------------------------------------------ hiện / ẩn theo lựa chọn
  var dependents = Array.prototype.slice.call(form.querySelectorAll("[data-depends]"));

  function controlValue(name, expected) {
    var inputs = form.querySelectorAll('[name="' + name + '"]');
    for (var i = 0; i < inputs.length; i++) {
      var input = inputs[i];
      if (input.type === "radio" && input.checked && input.value === expected) return true;
      if (input.type === "checkbox" && expected === "on" && input.checked) return true;
      if (input.tagName === "SELECT" && input.value === expected) return true;
    }
    return false;
  }

  function syncDependents(animate) {
    dependents.forEach(function (el) {
      var parts = el.getAttribute("data-depends").split(":");
      var show = controlValue(parts[0], parts[1]);
      var wasHidden = el.hidden;
      el.hidden = !show;
      el.querySelectorAll("input, select, textarea").forEach(function (input) {
        input.disabled = !show;
      });
      if (show && wasHidden && animate) {
        var first = el.querySelector("input:not([type=hidden]), select, textarea");
        if (first && el.id === "measure-panel") {
          el.scrollIntoView({ behavior: prefersReduced() ? "auto" : "smooth", block: "nearest" });
        }
      }
    });
  }

  function prefersReduced() {
    return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  form.addEventListener("change", function (event) {
    if (event.target.name) {
      clearError(event.target);
      syncDependents(true);
    }
  });
  form.addEventListener("input", function (event) {
    if (event.target.name) clearError(event.target);
  });
  syncDependents(false);

  // ------------------------------------------------------------ kiểm tra nhanh phía trình duyệt
  function fieldWrap(input) {
    return input.closest(".sv-field");
  }

  function clearError(input) {
    var wrap = fieldWrap(input);
    if (!wrap) return;
    wrap.classList.remove("has-error");
    wrap.querySelectorAll(".sv-error").forEach(function (n) { n.remove(); });
    wrap.querySelectorAll("[aria-invalid]").forEach(function (n) { n.removeAttribute("aria-invalid"); });
  }

  function showError(wrap, message) {
    if (wrap.querySelector(".sv-error")) return;
    var p = document.createElement("p");
    p.className = "sv-error";
    p.setAttribute("data-client", "");
    p.id = "err-client-" + wrap.id;
    p.textContent = message;
    wrap.appendChild(p);
    wrap.classList.add("has-error");
    var control = wrap.querySelector("input:not([type=checkbox]):not([type=radio]), select, textarea");
    if (control) {
      control.setAttribute("aria-invalid", "true");
      control.setAttribute("aria-describedby", p.id);
    }
  }

  var messages = {
    valueMissing: "Vui lòng điền thông tin này.",
    typeMismatch: "Định dạng chưa đúng.",
    rangeUnderflow: "Giá trị quá nhỏ — vui lòng kiểm tra lại.",
    rangeOverflow: "Giá trị quá lớn — vui lòng kiểm tra lại.",
    stepMismatch: "Vui lòng nhập tối đa một chữ số thập phân.",
    badInput: "Vui lòng nhập số hợp lệ."
  };

  function validate() {
    var firstBad = null;

    // Ô nhập thường
    form.querySelectorAll(".sv-field input, .sv-field select, .sv-field textarea").forEach(function (input) {
      if (input.disabled || input.type === "checkbox" || input.type === "radio") return;
      var v = input.validity;
      var wrap = fieldWrap(input);
      var required = wrap && wrap.querySelector(".sv-req");
      var missing = required && !String(input.value).trim();
      if (missing || !v.valid) {
        var key = missing ? "valueMissing" : Object.keys(messages).find(function (k) { return v[k]; });
        showError(wrap, messages[key] || "Vui lòng kiểm tra lại.");
        firstBad = firstBad || input;
      }
    });

    // Nhóm chọn nhiều bắt buộc + ô đồng ý
    form.querySelectorAll(".sv-field").forEach(function (wrap) {
      if (wrap.hidden || !wrap.querySelector(".sv-req")) return;
      var boxes = wrap.querySelectorAll("input[type=checkbox], input[type=radio]");
      if (!boxes.length) return;
      var anyChecked = Array.prototype.some.call(boxes, function (b) { return b.checked; });
      if (!anyChecked) {
        showError(wrap, boxes[0].type === "checkbox" && boxes.length > 1
          ? "Vui lòng chọn ít nhất một mục."
          : "Vui lòng xác nhận mục này.");
        firstBad = firstBad || boxes[0];
      }
    });

    // Ô đồng ý (checkbox đơn) — không có dấu * trong nhãn
    var consent = form.querySelector('[name="consent"]');
    if (consent && !consent.checked) {
      showError(fieldWrap(consent), "Vui lòng xác nhận để chúng tôi có thể liên hệ với bạn.");
      firstBad = firstBad || consent;
    }

    return firstBad;
  }

  // ------------------------------------------------------------ gửi
  var button = document.getElementById("submit-btn");
  var label = button && button.querySelector(".sv-btn__label");
  var original = label ? label.textContent : "";

  form.addEventListener("submit", function (event) {
    var bad = validate();
    if (bad) {
      event.preventDefault();
      var details = bad.closest("details");
      if (details) details.open = true;
      var target = fieldWrap(bad) || bad;
      target.scrollIntoView({ behavior: prefersReduced() ? "auto" : "smooth", block: "center" });
      bad.focus({ preventScroll: true });
      return;
    }
    if (button) {
      button.classList.add("is-loading");
      button.setAttribute("aria-busy", "true");
      button.disabled = true;
      if (label) label.textContent = "Đang gửi yêu cầu…";
    }
  });

  // Quay lại bằng nút Back: trả nút gửi về trạng thái ban đầu.
  window.addEventListener("pageshow", function () {
    if (!button) return;
    button.classList.remove("is-loading");
    button.removeAttribute("aria-busy");
    button.disabled = false;
    if (label) label.textContent = original;
  });

  // Có lỗi từ máy chủ: đưa người dùng tới bảng tóm tắt lỗi.
  var summary = document.getElementById("form-errors");
  if (summary) {
    summary.focus({ preventScroll: true });
    summary.scrollIntoView({ block: "center" });
  }

  // ------------------------------------------------------------ nút nổi (điện thoại)
  var sticky = document.getElementById("sv-sticky");
  var booking = form.closest(".sv-booking");
  var hero = document.querySelector(".sv-hero");
  if (sticky && booking && "IntersectionObserver" in window) {
    var heroVisible = true;
    var bookingVisible = false;
    var update = function () { sticky.hidden = heroVisible || bookingVisible; };
    new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.target === hero) heroVisible = e.isIntersecting;
        if (e.target === booking) bookingVisible = e.isIntersecting;
      });
      update();
    }, { threshold: 0 }).observe(booking);
    if (hero) {
      new IntersectionObserver(function (entries) {
        heroVisible = entries[0].isIntersecting;
        update();
      }).observe(hero);
    }
  }
})();
