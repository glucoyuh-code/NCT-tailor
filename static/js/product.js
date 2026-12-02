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
      // màu đang chọn (id trong database): dùng cho giỏ hàng và thử đồ ảo AI
      root.setAttribute("data-current-color", btn.getAttribute("data-color-id") || "");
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

    var choose = function (opt, silent) {
      options.forEach(function (o) { o.setAttribute("aria-selected", o === opt ? "true" : "false"); });
      var size = opt.getAttribute("data-size-option");
      if (!silent) root.dispatchEvent(new CustomEvent("pdp:size", { detail: size }));
      root.querySelectorAll("[data-stock-size]").forEach(function (row) {
        row.classList.toggle("is-current", row.getAttribute("data-stock-size") === size);
      });
      setOpen(false);
      if (!silent) toggle.focus();
    };

    // Chọn size từ bảng hướng dẫn → cập nhật ô "Kích cỡ"
    root.addEventListener("sg:size", function (e) {
      var opt = list.querySelector('[data-size-option="' + e.detail + '"]');
      if (opt) choose(opt, true);
    });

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

  /* ---------- giá theo quốc gia / ngôn ngữ đang chọn
     Tiếng Việt hoặc Việt Nam → VND; English → tiền tệ của quốc gia đã chọn.
     TỶ GIÁ CỐ ĐỊNH, ƯỚC TÍNH (1 đơn vị = ? VND) — cập nhật định kỳ. */
  var RATES = {
    VND: { rate: 1, step: 1, locale: "vi-VN" },
    USD: { rate: 26000, step: 10, locale: "en-US" },
    EUR: { rate: 28000, step: 10, locale: "de-DE" },
    GBP: { rate: 33000, step: 10, locale: "en-GB" },
    AUD: { rate: 17000, step: 10, locale: "en-AU" },
    SGD: { rate: 19500, step: 10, locale: "en-SG" },
    JPY: { rate: 170, step: 1000, locale: "ja-JP" },
    KRW: { rate: 18.5, step: 10000, locale: "ko-KR" }
  };
  var COUNTRY_CURRENCY = { VN: "VND", US: "USD", GB: "GBP", FR: "EUR", DE: "EUR", AU: "AUD", SG: "SGD", JP: "JPY", KR: "KRW", OTHER: "USD" };
  var COUNTRY_SYSTEM = { VN: "VN", GB: "UK", US: "US" };

  function currentLocale() {
    try {
      var raw = window.localStorage.getItem("nct.locale");
      return raw ? JSON.parse(raw) : null;
    } catch (e) { return null; }
  }

  function currencyFor(loc) {
    if (!loc || loc.language === "vi" || loc.country === "VN") return "VND";
    return COUNTRY_CURRENCY[loc.country] || "USD";
  }

  function renderPrices(loc) {
    var code = currencyFor(loc);
    var cfg = RATES[code];
    root.querySelectorAll("[data-price-vnd]").forEach(function (el) {
      var vnd = Number(el.getAttribute("data-price-vnd"));
      var amount = Math.round(vnd / cfg.rate / cfg.step) * cfg.step;
      var text;
      if (code === "VND") {
        text = amount.toLocaleString("vi-VN") + " ₫";
      } else {
        text = new Intl.NumberFormat(cfg.locale, { style: "currency", currency: code, maximumFractionDigits: 0 }).format(amount);
      }
      el.textContent = text;
      el.setAttribute("title", code === "VND" ? "" : "Quy đổi tham khảo từ " + vnd.toLocaleString("vi-VN") + " ₫");
    });
  }

  /* ---------- cửa sổ Hướng dẫn về kích cỡ */
  var sg = document.querySelector("[data-sg]");
  var sgOpenBtn = root.querySelector("[data-size-guide]");
  if (sg && sgOpenBtn) {
    var sysSelect = sg.querySelector("[data-sg-system]");
    var sizeSelect = sg.querySelector("[data-sg-size]");
    var body = sg.querySelector(".sg__body");
    var closeBtn = sg.querySelector(".sg__close");

    var applySystem = function () {
      var v = sysSelect.value.toLowerCase(); var key = "label" + v.charAt(0).toUpperCase() + v.slice(1);  // data-label-vn → dataset.labelVn
      Array.prototype.forEach.call(sizeSelect.options, function (o) { o.textContent = o.dataset[key] || o.value; });
    };

    var showSize = function (size) {
      sizeSelect.value = size;
      sg.querySelectorAll("[data-sg-row]").forEach(function (row) {
        row.hidden = row.getAttribute("data-sg-row") !== size;
      });
    };

    var openGuide = function () {
      var picked = root.querySelector("[data-size-option][aria-selected=true]");
      if (picked) showSize(picked.getAttribute("data-size-option"));
      sg.hidden = false;
      document.body.classList.add("is-locked");
      window.requestAnimationFrame(function () {
        window.requestAnimationFrame(function () { sg.classList.add("is-open"); syncTrack(); });
      });
      window.setTimeout(function () { closeBtn.focus(); }, 60);
    };

    var closeGuide = function () {
      if (sg.hidden) return;
      sg.classList.remove("is-open");
      document.body.classList.remove("is-locked");
      window.setTimeout(function () { sg.hidden = true; }, 450);
      sgOpenBtn.focus();
    };

    sgOpenBtn.addEventListener("click", openGuide);
    sg.querySelectorAll("[data-sg-close]").forEach(function (el) { el.addEventListener("click", closeGuide); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeGuide(); });
    body.addEventListener("scroll", function () { sg.classList.toggle("is-scrolled", body.scrollTop > 4); }, { passive: true });

    // Thanh trượt dưới bảng: phản ánh vị trí cuộn ngang; kéo/bấm để cuộn
    var wrap = sg.querySelector(".sg__table-wrap");
    var track = sg.querySelector("[data-sg-track]");
    var thumb = track && track.firstElementChild;
    var syncTrack = function () {
      if (!track) return;
      var ratio = wrap.clientWidth / wrap.scrollWidth;
      track.hidden = ratio >= 0.999;
      var w = track.clientWidth * ratio;
      var max = wrap.scrollWidth - wrap.clientWidth;
      thumb.style.setProperty("--w", w + "px");
      thumb.style.setProperty("--x", (max ? wrap.scrollLeft / max : 0) * (track.clientWidth - w) + "px");
    };
    if (track) {
      wrap.addEventListener("scroll", syncTrack, { passive: true });
      window.addEventListener("resize", syncTrack);
      var dragFrom = null;
      var scrollToPointer = function (clientX) {
        var r = track.getBoundingClientRect();
        var w = r.width * (wrap.clientWidth / wrap.scrollWidth);
        var t = Math.min(1, Math.max(0, (clientX - r.left - w / 2) / (r.width - w)));
        wrap.scrollLeft = t * (wrap.scrollWidth - wrap.clientWidth);
      };
      track.addEventListener("pointerdown", function (e) {
        dragFrom = e.pointerId; track.setPointerCapture(e.pointerId); scrollToPointer(e.clientX);
      });
      track.addEventListener("pointermove", function (e) { if (dragFrom === e.pointerId) scrollToPointer(e.clientX); });
      track.addEventListener("pointerup", function () { dragFrom = null; });
      // Kéo ngang trực tiếp trên bảng bằng chuột
      var grab = null;
      wrap.addEventListener("pointerdown", function (e) { if (e.pointerType === "mouse") grab = { x: e.clientX, left: wrap.scrollLeft }; });
      window.addEventListener("pointermove", function (e) { if (grab) wrap.scrollLeft = grab.left - (e.clientX - grab.x); });
      window.addEventListener("pointerup", function () { grab = null; });
    }

    sysSelect.addEventListener("change", applySystem);
    sizeSelect.addEventListener("change", function () {
      showSize(sizeSelect.value);
      root.dispatchEvent(new CustomEvent("sg:size", { detail: sizeSelect.value }));
    });
    // Chọn size ở ô "Kích cỡ" → bảng đổi theo
    root.addEventListener("pdp:size", function (e) { showSize(e.detail); });

    var loc = currentLocale();
    sysSelect.value = COUNTRY_SYSTEM[loc && loc.country] || (loc && loc.language === "en" ? "EU" : "VN");
    applySystem();
  }

  renderPrices(currentLocale());
  document.addEventListener("nct:locale", function (e) {
    renderPrices(e.detail);
    if (sg) {
      var s = sg.querySelector("[data-sg-system]");
      s.value = COUNTRY_SYSTEM[e.detail.country] || (e.detail.language === "en" ? "EU" : "VN");
      s.dispatchEvent(new Event("change"));
    }
  });

  /* ---------- giỏ hàng: thêm / bỏ sản phẩm (giỏ lưu trên máy chủ — shop/cart.py) */
  var cartBtn = root.querySelector("[data-cart]");
  if (cartBtn) {
    var text = cartBtn.querySelector("[data-cart-text]");
    var msg = root.querySelector("[data-cart-msg]");
    var csrf = document.querySelector('input[name="csrfmiddlewaretoken"]');
    var render = function (added) {
      cartBtn.classList.toggle("is-added", added);
      cartBtn.setAttribute("aria-pressed", added ? "true" : "false");
      cartBtn.setAttribute("aria-label", added ? "Bỏ khỏi giỏ hàng" : "Thêm vào giỏ hàng");
      if (text) text.textContent = added ? "Đã thêm vào giỏ hàng" : "Thêm vào giỏ hàng";
    };
    var say = function (t) {
      if (!msg) return;
      msg.textContent = t || "";
      msg.hidden = !t;
    };
    var updateBadge = function (count) {
      // huy hiệu số lượng trên icon giỏ ở header
      var tool = document.querySelector(".tool--cart");
      if (!tool) return;
      var badge = tool.querySelector(".tool__badge");
      if (!count) { if (badge) badge.remove(); return; }
      if (!badge) {
        badge = document.createElement("span");
        badge.className = "tool__badge";
        badge.setAttribute("aria-hidden", "true");
        tool.appendChild(badge);
      }
      badge.textContent = count > 9 ? "9+" : String(count);
    };
    var post = function (url, data) {
      var body = new FormData();
      Object.keys(data).forEach(function (k) { body.append(k, data[k]); });
      return fetch(url, {
        method: "POST", body: body, credentials: "same-origin",
        headers: { "X-CSRFToken": csrf ? csrf.value : "", "X-Requested-With": "XMLHttpRequest" },
      }).then(function (res) {
        return res.json().then(function (json) {
          if (!res.ok || !json.ok) throw new Error(json.error || "Chưa cập nhật được giỏ hàng.");
          return json;
        });
      });
    };
    var timer = null;
    var animate = function (adding) {
      clearTimeout(timer);
      cartBtn.classList.remove("is-adding", "is-removing");
      void cartBtn.offsetWidth;  // chạy lại animation khi bấm liên tục
      cartBtn.classList.add(adding ? "is-adding" : "is-removing");
      render(adding);
      timer = setTimeout(function () { cartBtn.classList.remove("is-adding", "is-removing"); }, 1300);
    };
    var busy = false;
    cartBtn.addEventListener("click", function () {
      if (busy) return;
      var adding = !cartBtn.classList.contains("is-added");
      say("");
      var data = { product: cartBtn.getAttribute("data-product") };
      if (adding) {
        var picked = root.querySelector("[data-size-option][aria-selected=true]");
        if (cartBtn.getAttribute("data-needs-size") && !picked) {
          say("Vui lòng chọn kích cỡ trước khi thêm vào giỏ.");
          var toggle = root.querySelector("[data-size-toggle]");
          if (toggle && toggle.getAttribute("aria-expanded") !== "true") toggle.click();
          return;
        }
        data.color = root.getAttribute("data-current-color") || "";
        data.size = picked ? picked.getAttribute("data-size-option") : "";
        data.quantity = "1";
      }
      busy = true;
      post(cartBtn.getAttribute(adding ? "data-add-url" : "data-remove-url"), data)
        .then(function (json) { animate(adding); updateBadge(json.count); })
        .catch(function (err) { say(err.message); })
        .finally(function () { busy = false; });
    });
  }

  /* ---------- cửa sổ Chính sách giao hàng và đổi hàng (các màn trượt ngang, không chuyển trang) */
  var pol = document.querySelector("[data-pol]");
  var polTrigger = root.querySelector("[data-pol-trigger]");
  if (pol && polTrigger) {
    var views = Array.prototype.slice.call(pol.querySelectorAll("[data-pol-view]"));
    var lastOpener = null;
    var showView = function (name) {
      views.forEach(function (v) {
        var on = v.getAttribute("data-pol-view") === name;
        v.classList.toggle("is-active", on);
        v.classList.toggle("is-behind", !on && v.getAttribute("data-pol-view") === "menu" && name !== "menu");
        v.setAttribute("aria-hidden", on ? "false" : "true");
        if (on) {
          var b = v.querySelector(".sg__body"); b.scrollTop = 0; v.classList.remove("is-scrolled");
          window.setTimeout(function () { (v.querySelector("[data-pol-back]") || v.querySelector(".sg__close")).focus(); }, 60);
        }
      });
    };
    var openPol = function () {
      showView("menu");
      pol.hidden = false;
      document.body.classList.add("is-locked");
      window.requestAnimationFrame(function () {
        window.requestAnimationFrame(function () { pol.classList.add("is-open"); });
      });
    };
    var closePol = function () {
      if (pol.hidden) return;
      pol.classList.remove("is-open");
      document.body.classList.remove("is-locked");
      window.setTimeout(function () { pol.hidden = true; }, 450);
      polTrigger.focus();
    };
    polTrigger.addEventListener("click", openPol);
    pol.querySelectorAll("[data-pol-close]").forEach(function (el) { el.addEventListener("click", closePol); });
    pol.querySelectorAll("[data-pol-open]").forEach(function (el) {
      el.addEventListener("click", function () { lastOpener = el; showView(el.getAttribute("data-pol-open")); });
    });
    pol.querySelectorAll("[data-pol-back]").forEach(function (el) {
      el.addEventListener("click", function () {
        showView("menu");
        if (lastOpener) window.setTimeout(function () { lastOpener.focus(); }, 60);
      });
    });
    views.forEach(function (v) {
      var b = v.querySelector(".sg__body");
      b.addEventListener("scroll", function () { v.classList.toggle("is-scrolled", b.scrollTop > 4); }, { passive: true });
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") closePol(); });
  }
})();
