/*
  Trang chi tiết sản phẩm (templates/product_detail.html).
  - Màu: bấm ảnh thu nhỏ → đổi tên màu + bộ ảnh.
  - Kích cỡ: nút mở/đóng danh sách; chọn size → đóng danh sách, hiện size cạnh "Kích cỡ".
  - Mô tả: 3 dòng + mờ dần; "Xem thêm" / "Thu gọn".
  - Mục mở rộng (+ / −).
*/
(function () {
  "use strict";
  var root = document.querySelector("[data-pdp]");
  if (!root) return;

  /* ---------- màu */
  var colorName = root.querySelector("[data-colorname]");
  root.querySelectorAll("[data-swatch]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var color = btn.getAttribute("data-swatch");
      root.querySelectorAll(".pdp2__images").forEach(function (g) {
        g.classList.toggle("is-hidden", g.getAttribute("data-color") !== color);
      });
      root.querySelectorAll("[data-swatch]").forEach(function (b) {
        b.classList.toggle("is-active", b === btn);
        b.setAttribute("aria-pressed", b === btn ? "true" : "false");
      });
      if (colorName) colorName.textContent = color;
    });
  });

  /* ---------- kích cỡ */
  var sizeBox = root.querySelector("[data-size]");
  if (sizeBox) {
    var toggle = sizeBox.querySelector("[data-size-toggle]");
    var list = sizeBox.querySelector("[role=listbox]");
    var label = sizeBox.querySelector("[data-size-label]");
    var value = sizeBox.querySelector("[data-size-value]");
    var options = Array.prototype.slice.call(list.querySelectorAll("[data-size-option]"));

    var setOpen = function (open) {
      list.hidden = !open;
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      sizeBox.classList.toggle("is-open", open);
      // Đang mở: luôn hiện "Chọn kích cỡ"; đóng lại mà đã chọn: "Kích cỡ   48"
      var chosen = list.querySelector("[aria-selected=true]");
      label.textContent = open || !chosen ? "Chọn kích cỡ" : "Kích cỡ";
      value.textContent = open || !chosen ? "" : chosen.getAttribute("data-size-option");
      if (open) (chosen || options[0]).focus();
    };

    var choose = function (opt) {
      options.forEach(function (o) { o.setAttribute("aria-selected", o === opt ? "true" : "false"); });
      var size = opt.getAttribute("data-size-option");
      root.querySelectorAll("[data-stock-size]").forEach(function (row) {
        row.classList.toggle("is-current", row.getAttribute("data-stock-size") === size);
      });
      setOpen(false);
      toggle.focus();
    };

    toggle.addEventListener("click", function () { setOpen(list.hidden); });
    options.forEach(function (opt, i) {
      opt.addEventListener("click", function () { choose(opt); });
      opt.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); choose(opt); }
        else if (e.key === "ArrowDown") { e.preventDefault(); (options[i + 1] || opt).focus(); }
        else if (e.key === "ArrowUp") { e.preventDefault(); (options[i - 1] || opt).focus(); }
        else if (e.key === "Escape") { setOpen(false); toggle.focus(); }
      });
    });
    document.addEventListener("click", function (e) {
      if (!list.hidden && !sizeBox.contains(e.target)) setOpen(false);
    });
  }

  /* ---------- mô tả */
  var desc = root.querySelector("[data-desc]");
  if (desc) {
    var more = desc.querySelector("[data-desc-toggle]");
    var body = desc.querySelector(".pdp2__desc-body");
    // Mô tả ngắn (không vượt 3 dòng): ẩn nút
    if (body.scrollHeight <= body.clientHeight + 2) {
      more.hidden = true;
      desc.classList.add("is-open");
    }
    more.addEventListener("click", function () {
      var open = !desc.classList.contains("is-open");
      desc.classList.toggle("is-open", open);
      more.setAttribute("aria-expanded", open ? "true" : "false");
      more.textContent = open ? "Thu gọn" : "Xem thêm";
      if (!open) desc.scrollIntoView({ block: "nearest" });
    });
  }

  /* ---------- mục mở rộng */
  root.querySelectorAll("[data-acc]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var open = btn.getAttribute("aria-expanded") !== "true";
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.closest(".pdp2__acc-item").classList.toggle("is-open", open);
    });
  });
})();
