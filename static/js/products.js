/*
  Trang danh sách sản phẩm.
  - Rê chuột vào ảnh: lướt sang trái tới ảnh tiếp theo; rời chuột: về ảnh đầu.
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
    gallery.style.setProperty("--i", idx);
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
        card.querySelector("[data-colorname]").textContent = color;
      });
    });
  });

  // menus
  var toggles = Array.prototype.slice.call(root.querySelectorAll(".plp__toggle"));
  function closeMenus(except) {
    toggles.forEach(function (t) {
      if (t === except) return;
      t.setAttribute("aria-expanded", "false");
      document.getElementById(t.getAttribute("aria-controls")).hidden = true;
    });
  }
  toggles.forEach(function (t) {
    t.addEventListener("click", function () {
      var open = t.getAttribute("aria-expanded") !== "true";
      closeMenus(t);
      t.setAttribute("aria-expanded", open ? "true" : "false");
      document.getElementById(t.getAttribute("aria-controls")).hidden = !open;
    });
  });
  document.addEventListener("click", function (e) { if (!e.target.closest(".plp__menu")) closeMenus(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeMenus(); });

  function setActive(btn) {
    btn.parentElement.querySelectorAll(".plp__option").forEach(function (o) { o.classList.toggle("is-active", o === btn); });
  }

  // lọc màu
  root.querySelectorAll("[data-filter]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var color = btn.getAttribute("data-filter");
      var shown = 0;
      cards.forEach(function (card) {
        var match = !color || card.getAttribute("data-colors").split("|").indexOf(color) !== -1;
        card.classList.toggle("is-filtered", !match);
        if (match) {
          shown++;
          var sw = color && card.querySelector('[data-swatch="' + color + '"]');
          if (sw) sw.click();
        }
      });
      root.querySelector("[data-count]").textContent = shown;
      root.querySelector("[data-none]").hidden = shown > 0;
      setActive(btn);
      closeMenus();
    });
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

  // số cột
  root.querySelectorAll("[data-cols]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      grid.setAttribute("data-cols", btn.getAttribute("data-cols"));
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
