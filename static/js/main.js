/*
  NCT Tailor — hành vi chung cho mọi trang (không dùng thư viện).
  1. Header: viền khi cuộn. Trang chủ: trong suốt trên hero, rê chuột vào → nền trắng,
     rê chuột ra → trong suốt lại, cuộn qua hero → nền navy.
  2. Menu hamburger: bảng trượt trái, nhóm bấm để mở rộng, khoá cuộn, giữ focus, Esc để đóng.
  3. Ô tìm kiếm thả xuống. Không có JS thì link Search mở trang /search/.
  4. Hộp chọn quốc gia / ngôn ngữ: tự hiện lần đầu, lưu localStorage, mở lại từ footer.
*/
(function () {
  "use strict";

  var FOCUSABLE = 'a[href], button:not([disabled]), input, select, textarea, [tabindex]:not([tabindex="-1"])';

  function trapFocus(container, event) {
    if (event.key !== "Tab") return;
    var items = Array.prototype.filter.call(container.querySelectorAll(FOCUSABLE), function (el) {
      return el.offsetParent !== null;
    });
    if (!items.length) return;
    var first = items[0];
    var last = items[items.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  }

  /* ---------------------------------------------------------- header */
  var header = document.getElementById("site-header");
  var overlay = header && header.classList.contains("site-header--overlay");
  var hero = document.querySelector(".hero");

  if (header) {
    var onScroll = function () {
      header.classList.toggle("is-scrolled", window.scrollY > 4);
      if (overlay) {
        var limit = hero ? hero.offsetHeight - header.offsetHeight : 0;
        header.classList.toggle("is-solid", window.scrollY > limit);
      }
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);

    if (overlay) {
      // Chỉ thiết bị có chuột: trên điện thoại một cú chạm không nên giữ header ở nền trắng
      var canHover = window.matchMedia("(hover: hover) and (pointer: fine)");
      header.addEventListener("mouseenter", function () { if (canHover.matches) header.classList.add("is-hover"); });
      header.addEventListener("mouseleave", function () { header.classList.remove("is-hover"); });
      // Bàn phím: khi focus nằm trong header cũng chuyển nền trắng cho dễ nhìn
      header.addEventListener("focusin", function () { header.classList.add("is-hover"); });
      header.addEventListener("focusout", function (event) {
        if (!header.contains(event.relatedTarget)) header.classList.remove("is-hover");
      });
    }
  }

  /* ---------------------------------------------------------- search */
  var searchToggle = document.getElementById("search-toggle");
  var searchPanel = document.getElementById("search-panel");
  var searchInput = document.getElementById("site-search");

  function setSearch(open) {
    if (!searchToggle || !searchPanel) return;
    searchToggle.setAttribute("aria-expanded", open ? "true" : "false");
    searchPanel.hidden = !open;
    if (header) header.classList.toggle("is-search", open);
    if (open && searchInput) {
      window.setTimeout(function () { searchInput.focus(); }, 20);
    }
  }

  if (searchToggle && searchPanel) {
    searchToggle.addEventListener("click", function (event) {
      event.preventDefault();
      setSearch(searchToggle.getAttribute("aria-expanded") !== "true");
    });
  }

  /* ---------------------------------------------------------- menu */
  var menuToggle = document.getElementById("menu-toggle");
  var menu = document.getElementById("site-menu");
  var menuPanel = menu && menu.querySelector(".menu__panel");
  var menuCloseTimer = null;

  function openMenu() {
    if (!menu) return;
    window.clearTimeout(menuCloseTimer);
    setSearch(false);
    menu.hidden = false;
    document.body.classList.add("is-locked");
    menuToggle.setAttribute("aria-expanded", "true");
    menuToggle.setAttribute("aria-label", "Đóng menu");
    // khung hình kế tiếp để transition chạy
    window.requestAnimationFrame(function () {
      window.requestAnimationFrame(function () { menu.classList.add("is-open"); });
    });
    var firstLink = menu.querySelector(".menu__group-btn");
    window.setTimeout(function () { (firstLink || menuPanel).focus(); }, 60);
  }

  function closeMenu(returnFocus) {
    if (!menu || menu.hidden) return;
    menu.classList.remove("is-open");
    menuToggle.setAttribute("aria-expanded", "false");
    menuToggle.setAttribute("aria-label", "Mở menu");
    document.body.classList.remove("is-locked");
    menuCloseTimer = window.setTimeout(function () { menu.hidden = true; }, 450);
    if (returnFocus !== false) menuToggle.focus();
  }

  if (menuToggle && menu) {
    menuToggle.addEventListener("click", function () {
      if (menu.hidden) openMenu(); else closeMenu();
    });
    // Nhóm menu: bấm tên nhóm để mở rộng / thu gọn
    menu.querySelectorAll(".menu__group-btn").forEach(function (button) {
      button.addEventListener("click", function () {
        var group = button.closest(".menu__group");
        var open = !group.classList.contains("is-open");
        group.classList.toggle("is-open", open);
        button.setAttribute("aria-expanded", open ? "true" : "false");
      });
    });
    menu.addEventListener("click", function (event) {
      if (event.target.closest("[data-menu-close]")) closeMenu();
      else if (event.target.closest("a")) closeMenu(false);
    });
    menu.addEventListener("keydown", function (event) { trapFocus(menuPanel, event); });
  }

  /* ---------------------------------------------------------- locale */
  var STORE_KEY = "nct.locale";
  var DISMISS_KEY = "nct.locale.dismissed";
  var locale = document.getElementById("locale");
  var localeForm = document.getElementById("locale-form");

  function readStore(storage, key) {
    try { return storage.getItem(key); } catch (e) { return null; }
  }

  function writeStore(storage, key, value) {
    try { storage.setItem(key, value); } catch (e) { /* trình duyệt chặn lưu trữ */ }
  }

  function savedLocale() {
    var raw = readStore(window.localStorage, STORE_KEY);
    if (!raw) return null;
    try { return JSON.parse(raw); } catch (e) { return null; }
  }

  function optionLabel(select, value) {
    var option = select && select.querySelector('option[value="' + value + '"]');
    return option ? option.textContent : value;
  }

  function renderSummary() {
    if (!localeForm) return;
    var saved = savedLocale();
    var country = localeForm.elements.country;
    var language = localeForm.elements.language;
    if (saved) {
      country.value = saved.country;
      language.value = saved.language;
    }
    var text = optionLabel(country, country.value) + ", " + optionLabel(language, language.value);
    document.querySelectorAll("[data-locale-summary]").forEach(function (el) { el.textContent = text; });
  }

  var lastLocaleTrigger = null;

  function openLocale(byUser) {
    if (!locale) return;
    locale.hidden = false;
    window.requestAnimationFrame(function () {
      window.requestAnimationFrame(function () { locale.classList.add("is-open"); });
    });
    // Tự hiện lần đầu: không cướp focus. Mở bằng nút: chuyển focus vào hộp.
    if (byUser) {
      window.setTimeout(function () { localeForm.elements.country.focus(); }, 60);
    }
  }

  function closeLocale() {
    if (!locale || locale.hidden) return;
    locale.classList.remove("is-open");
    window.setTimeout(function () { locale.hidden = true; }, 450);
    if (lastLocaleTrigger) {
      lastLocaleTrigger.focus();
      lastLocaleTrigger = null;
    }
  }

  if (locale && localeForm) {
    renderSummary();

    localeForm.addEventListener("submit", function (event) {
      event.preventDefault();
      var choice = {
        country: localeForm.elements.country.value,
        language: localeForm.elements.language.value,
        savedAt: new Date().toISOString()
      };
      writeStore(window.localStorage, STORE_KEY, JSON.stringify(choice));
      renderSummary();
      document.documentElement.setAttribute("data-locale", choice.country + "-" + choice.language);
      closeLocale();
    });

    locale.addEventListener("click", function (event) {
      if (event.target.closest("[data-locale-close]")) {
        // Đóng mà chưa xác nhận: không hỏi lại trong phiên này, nhưng sẽ hỏi ở lần ghé sau.
        writeStore(window.sessionStorage, DISMISS_KEY, "1");
        closeLocale();
      }
    });

    document.querySelectorAll("[data-locale-open]").forEach(function (button) {
      button.addEventListener("click", function () {
        lastLocaleTrigger = button;
        openLocale(true);
      });
    });

    var saved = savedLocale();
    if (saved) {
      document.documentElement.setAttribute("data-locale", saved.country + "-" + saved.language);
    } else if (!readStore(window.sessionStorage, DISMISS_KEY)) {
      window.setTimeout(function () { openLocale(false); }, 1400);
    }
  }

  /* ---------------------------------------------------------- Escape */
  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape") return;
    if (menu && !menu.hidden) {
      closeMenu();
    } else if (searchPanel && !searchPanel.hidden) {
      setSearch(false);
      searchToggle.focus();
    } else if (locale && !locale.hidden) {
      writeStore(window.sessionStorage, DISMISS_KEY, "1");
      closeLocale();
    }
  });
})();
