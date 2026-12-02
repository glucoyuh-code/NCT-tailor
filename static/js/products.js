/*
  Trang danh sách sản phẩm.
  - Rê chuột vào ảnh: ảnh tiếp theo hiện dần (crossfade); rời chuột: về ảnh đầu.
  - Mũi tên < >: xem từng ảnh (bàn phím và điện thoại).
  - Chấm màu: đổi bộ ảnh theo màu ngay trên trang.
  - Lọc màu, sắp xếp theo tên, đổi số cột.
*/
(function () {
  "use strict";
  var root = document.querySelector("[data-plp]");
  if (!root) return;
  var grid = root.querySelector("[data-grid]");
  var cards = Array.prototype.slice.call(grid.querySelectorAll(".pcard"));
  var hoverable = window.matchMedia("(hover: hover)");

  function activeGallery(card) {
    return card.querySelector(".pcard__gallery:not(.is-hidden)");
  }

  function show(gallery, i) {
    var n = gallery.querySelectorAll(".pcard__img").length;
    var idx = ((i % n) + n) % n;
    gallery.dataset.index = idx;
    gallery.querySelectorAll(".pcard__img").forEach(function (img, k) {
      img.classList.toggle("is-current", k === idx);
    });
  }

  cards.forEach(function (card) {
    card.querySelectorAll(".pcard__gallery").forEach(function (g) {
      show(g, 0);
      g.addEventListener("mouseenter", function () {
        if (hoverable.matches && g.querySelectorAll(".pcard__img").length > 1) show(g, 1);
      });
      g.addEventListener("mouseleave", function () {
        if (hoverable.matches) show(g, 0);
      });
      var prev = g.querySelector("[data-prev]");
      var next = g.querySelector("[data-next]");
      if (prev) prev.addEventListener("click", function () { show(g, +g.dataset.index - 1); });
      if (next) next.addEventListener("click", function () { show(g, +g.dataset.index + 1); });
    });

    card.querySelectorAll("[data-swatch]").forEach(function (sw) {
      sw.addEventListener("click", function () {
        var color = sw.getAttribute("data-swatch");
        card.querySelectorAll(".pcard__gallery").forEach(function (g) {
          var on = g.getAttribute("data-color") === color;
          g.classList.toggle("is-hidden", !on);
          if (on) show(g, 0);
        });
        card.querySelectorAll("[data-swatch]").forEach(function (b) {
          var on = b === sw;
          b.classList.toggle("is-active", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        });
        var cn = card.querySelector("[data-colorname]");
        if (cn) cn.textContent = color;
        // màu thuộc sản phẩm khác cùng dòng → tên + liên kết đổi theo
        var nameLink = card.querySelector("[data-card-name]");
        if (nameLink && sw.getAttribute("data-title")) {
          nameLink.textContent = sw.getAttribute("data-title");
          nameLink.setAttribute("href", sw.getAttribute("data-url"));
        }
        var cartBtn = card.querySelector("[data-card-cart]");
        if (cartBtn && sw.getAttribute("data-product")) {
          var pid = sw.getAttribute("data-product");
          cartBtn.setAttribute("data-product", pid);
          cartBtn.setAttribute("data-color", sw.getAttribute("data-color-id") || "");
          cartBtn.setAttribute("data-name", sw.getAttribute("data-title"));
          cartBtn.hidden = !sw.getAttribute("data-can-buy");
          if (!(pid in inCart)) inCart[pid] = !!sw.getAttribute("data-in-cart");
          if (cartBtn._render) cartBtn._render();
        }
      });
    });
  });

  // thêm nhanh vào giỏ (giỏ trên máy chủ — shop/cart.py; cùng hiệu ứng với trang chi tiết)
  var grid = root.querySelector("[data-grid]");
  var csrf = root.querySelector('input[name="csrfmiddlewaretoken"]');
  var inCart = {};   // id sản phẩm → đang có trong giỏ (cập nhật sau mỗi lần bấm)
  root.querySelectorAll("[data-swatch][data-product]").forEach(function (sw) {
    var pid = sw.getAttribute("data-product");
    if (!(pid in inCart)) inCart[pid] = !!sw.getAttribute("data-in-cart");
  });
  function updateBadge(count) {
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
  }
  root.querySelectorAll("[data-card-cart]").forEach(function (btn) {
    var timer = null;
    var busy = false;
    function render() {
      var added = !!inCart[btn.getAttribute("data-product")];
      var name = btn.getAttribute("data-name");
      btn.classList.toggle("is-added", added);
      btn.setAttribute("aria-pressed", added ? "true" : "false");
      btn.setAttribute("aria-label", (added ? "Bỏ " + name + " khỏi giỏ hàng" : "Thêm " + name + " vào giỏ hàng"));
    }
    btn._render = render;
    render();
    btn.addEventListener("click", function () {
      if (busy) return;
      var pid = btn.getAttribute("data-product");
      var adding = !inCart[pid];
      var body = new FormData();
      body.append("product", pid);
      if (adding) { body.append("color", btn.getAttribute("data-color") || ""); body.append("quantity", "1"); }
      busy = true;
      fetch(grid.getAttribute(adding ? "data-add-url" : "data-remove-url"), {
        method: "POST", body: body, credentials: "same-origin",
        headers: { "X-CSRFToken": csrf ? csrf.value : "", "X-Requested-With": "XMLHttpRequest" },
      })
        .then(function (res) { return res.json(); })
        .then(function (json) {
          if (!json.ok) throw new Error(json.error);
          inCart[pid] = adding;
          updateBadge(json.count);
          clearTimeout(timer);
          btn.classList.remove("is-adding", "is-removing");
          void btn.offsetWidth;
          btn.classList.add(adding ? "is-adding" : "is-removing");
          render();
          timer = setTimeout(function () { btn.classList.remove("is-adding", "is-removing"); }, 1300);
        })
        .catch(function () { /* giữ nguyên trạng thái nút */ })
        .finally(function () { busy = false; });
    });
  });

  // menus (sắp xếp)
  var toggles = Array.prototype.slice.call(root.querySelectorAll(".plp__toggle:not([data-filter-toggle])"));
  function closeMenus(except) {
    toggles.forEach(function (t) {
      if (t === except) return;
      t.setAttribute("aria-expanded", "false");
      var pane = document.getElementById(t.getAttribute("aria-controls")); if (pane) pane.hidden = true;
    });
  }
  toggles.forEach(function (t) {
    t.addEventListener("click", function () {
      var open = t.getAttribute("aria-expanded") !== "true";
      closeMenus(t);
      setFilter(false);
      t.setAttribute("aria-expanded", open ? "true" : "false");
      var pane = document.getElementById(t.getAttribute("aria-controls")); if (pane) pane.hidden = !open;
    });
  });
  document.addEventListener("click", function (e) { if (!e.target.closest(".plp__menu")) closeMenus(); });

  function setActive(btn) {
    btn.parentElement.querySelectorAll(".plp__option").forEach(function (o) { o.classList.toggle("is-active", o === btn); });
  }

  // lọc màu: bảng checkbox phủ lên lưới, tích là lọc ngay (chọn được nhiều màu)
  var filterToggle = root.querySelector("[data-filter-toggle]");
  var filterPanel = root.querySelector("[data-filter-panel]");
  var checks = Array.prototype.slice.call(root.querySelectorAll("[data-color-check]"));
  var badge = root.querySelector("[data-filter-count]");

  function setFilter(open) {
    filterPanel.hidden = !open;
    filterToggle.setAttribute("aria-expanded", open ? "true" : "false");
    root.classList.toggle("is-filtering", open);
    if (open) { closeMenus(); (checks[0] || filterPanel).focus(); }
  }

  function applyFilter() {
    var picked = checks.filter(function (c) { return c.checked; }).map(function (c) { return c.value; });
    var shown = 0;
    cards.forEach(function (card) {
      var groups = card.getAttribute("data-colors").split("|");
      var match = !picked.length || groups.some(function (g) { return picked.indexOf(g) !== -1; });
      card.classList.toggle("is-filtered", !match);
      if (match) {
        shown++;
        // chuyển ảnh sang màu thuộc nhóm đã chọn (khi sản phẩm có nhiều màu)
        var sw = picked.length && card.querySelector('[data-group="' + picked.filter(function (g) { return groups.indexOf(g) !== -1; })[0] + '"]');
        if (sw && !sw.classList.contains("is-active")) sw.click();
      }
    });
    var countEl = root.querySelector("[data-count]");
    if (countEl) countEl.textContent = shown;
    root.querySelector("[data-none]").hidden = shown > 0;
    badge.hidden = !picked.length;
    badge.textContent = picked.length ? "(" + picked.length + ")" : "";
  }

  filterToggle.addEventListener("click", function () { setFilter(filterPanel.hidden); });
  root.querySelector("[data-filter-close]").addEventListener("click", function () { setFilter(false); filterToggle.focus(); });
  checks.forEach(function (c) { c.addEventListener("change", applyFilter); });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    closeMenus();
    if (!filterPanel.hidden) { setFilter(false); filterToggle.focus(); }
  });

  // sắp xếp
  root.querySelectorAll("[data-sort]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var mode = btn.getAttribute("data-sort");
      var sorted = cards.slice().sort(function (a, b) {
        if (mode === "az") return a.dataset.name.localeCompare(b.dataset.name, "vi");
        if (mode === "za") return b.dataset.name.localeCompare(a.dataset.name, "vi");
        return a.dataset.order - b.dataset.order;
      });
      sorted.forEach(function (c) { grid.appendChild(c); });
      setActive(btn);
      closeMenus();
    });
  });

  // poster chiếm 2 ô: luôn đứng sau 2 hàng sản phẩm đang hiện (theo số cột, sau lọc/sắp xếp)
  var poster = grid.querySelector("[data-poster]");
  function placePoster() {
    if (!poster) return;
    var cols = getComputedStyle(grid).gridTemplateColumns.split(" ").length;
    var visible = cards.filter(function (c) { return !c.classList.contains("is-filtered"); });
    var at = cols * 2;
    poster.classList.toggle("is-off", visible.length < at);
    if (visible.length > at) grid.insertBefore(poster, visible[at]);
    else grid.appendChild(poster);
  }
  window.addEventListener("resize", placePoster);
  checks.forEach(function (c) { c.addEventListener("change", placePoster); });
  root.querySelectorAll("[data-sort]").forEach(function (b) { b.addEventListener("click", placePoster); });

  // số cột
  root.querySelectorAll("[data-cols]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      grid.setAttribute("data-cols", btn.getAttribute("data-cols"));
      placePoster();
      root.querySelectorAll("[data-cols]").forEach(function (b) {
        var on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
    });
  });
  // ít sản phẩm (≤ 3): mặc định 3 cột cho lưới đầy đặn
  var startCols = cards.length <= 3 ? "3" : "4";
  var startBtn = root.querySelector('[data-cols="' + startCols + '"]');
  if (startBtn) startBtn.click();
})();
