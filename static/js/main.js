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

  /* reveal: tách h1 đầu trang thành từng ký tự để CSS cho hiện lần lượt (style.css → .rv-title).
     Giữ nguyên textContent (đổi ngôn ngữ vẫn dùng được); trình đọc màn hình đọc aria-label. */
  if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    document.querySelectorAll("main h1:not(.sr-only):not(.nh-hero__title):not(.hero__title)").forEach(function (h1) {
      var text = h1.textContent.replace(/\s+/g, " ").trim();
      var i = 0;
      // tiêu đề có bản dịch (data-text-vi) được thay textContent khi đổi ngôn ngữ: không dùng aria-label
      var plain = !h1.hasAttribute("data-text-vi");
      if (plain) h1.setAttribute("aria-label", text);

      // thay từng đoạn chữ (kể cả trong span con như .hero__line) bằng các từ → ký tự
      var walker = document.createTreeWalker(h1, NodeFilter.SHOW_TEXT);
      var nodes = [];
      while (walker.nextNode()) nodes.push(walker.currentNode);
      nodes.forEach(function (node) {
        var frag = document.createDocumentFragment();
        node.textContent.split(/(\s+)/).forEach(function (part) {
          if (!part) return;
          if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(" ")); return; }
          var wordEl = document.createElement("span");
          wordEl.className = "rv-word";
          if (plain) wordEl.setAttribute("aria-hidden", "true");
          Array.from(part).forEach(function (ch) {
            var c = document.createElement("span");
            c.className = "rv-char";
            c.style.setProperty("--i", i++);
            c.textContent = ch;
            wordEl.appendChild(c);
          });
          frag.appendChild(wordEl);
        });
        node.parentNode.replaceChild(frag, node);
      });
      h1.classList.add("rv-title");
    });
  }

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

  if (header) {
    var onScroll = function () {
      header.classList.toggle("is-scrolled", window.scrollY > 4);
      if (overlay) {
        // hero trang chủ hoặc banner trang danh sách; không có banner → luôn nền navy
        var hero = document.querySelector(".hero, .plp__hero");
        if (!hero) { header.classList.add("is-solid"); return; }
        header.classList.toggle("is-solid", window.scrollY > hero.offsetHeight - header.offsetHeight);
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

  var localizedText = Array.from(document.querySelectorAll("[data-text-vi]"), function (element) {
    return { element: element, english: element.textContent };
  });

  function renderLocalizedText(choice) {
    if (!localizedText.length) return;
    var vietnamese = choice && choice.language === "vi";
    localizedText.forEach(function (text) {
      text.element.textContent = vietnamese ? text.element.dataset.textVi : text.english;
    });
    document.querySelectorAll("[data-process-language]").forEach(function (section) {
      section.lang = vietnamese ? "vi" : "en";
    });
    var title = document.querySelector("[data-process-title]");
    var description = document.querySelector("[data-process-description]");
    var meta = document.querySelector('meta[name="description"]');
    if (title) document.title = title.textContent + " · NCT Tailor";
    if (description && meta) meta.content = description.textContent;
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
      renderLocalizedText(choice);
      document.documentElement.setAttribute("data-locale", choice.country + "-" + choice.language);
      // Báo cho các trang khác (giá theo tiền tệ, hệ size…) cập nhật ngay
      document.dispatchEvent(new CustomEvent("nct:locale", { detail: choice }));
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
    renderLocalizedText(saved);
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

/*
  Đặt lịch 3 bước (templates/partials/booking_form.html).
  B1 tìm khung giờ → B2 nhập thông tin → B3 đã đặt.
  Khung đã có người đặt: hiện các khung trống gần nhất để khách chọn.
*/
(function () {
  "use strict";

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  document.querySelectorAll("[data-booking]").forEach(function (box) {
    var csrf = box.querySelector("[name=csrfmiddlewaretoken]").value;
    var search = box.querySelector('[data-step="search"]');
    var details = box.querySelector('[data-step="details"]');
    var done = box.querySelector('[data-step="done"]');
    var chosen = null; // {date, time, label}

    function post(url, data) {
      var body = new URLSearchParams(data);
      return fetch(url, {
        method: "POST",
        headers: { "X-CSRFToken": csrf, "Content-Type": "application/x-www-form-urlencoded" },
        body: body,
        credentials: "same-origin"
      }).then(function (r) { return r.json(); });
    }

    function clearErrors(form) {
      form.querySelectorAll(".bk__error").forEach(function (e) { e.remove(); });
      form.querySelectorAll("[aria-invalid]").forEach(function (f) { f.removeAttribute("aria-invalid"); });
    }

    function showErrors(form, errors) {
      Object.keys(errors).forEach(function (name) {
        var field = form.querySelector('[name="' + name + '"]');
        if (!field) return;
        field.setAttribute("aria-invalid", "true");
        field.closest(".bk__field").appendChild(el("span", "bk__error", errors[name]));
      });
      var first = form.querySelector("[aria-invalid]");
      if (first) first.focus();
    }

    function step(which) {
      [search, details, done].forEach(function (s) { s.hidden = s !== which; });
    }

    function searchData() {
      var f = new FormData(search);
      return { date: f.get("date"), time: f.get("time"), service: f.get("service"), people: f.get("people") };
    }

    function goDetails(slot) {
      chosen = slot;
      var serviceSel = search.querySelector('[name="service"]');
      var svc = serviceSel.options[serviceSel.selectedIndex].text;
      var people = search.querySelector('[name="people"]').value;
      details.querySelector("[data-chosen]").textContent = slot.label + " · " + svc + " · " + people + " người";
      details.querySelector("[data-result]").textContent = "";
      step(details);
      details.querySelector('[name="name"]').focus();
    }

    function renderSuggestions(target, reason, suggestions) {
      target.textContent = "";
      target.appendChild(el("p", "bk__msg bk__msg--warn", reason));
      if (!suggestions.length) {
        target.appendChild(el("p", "bk__msg", "Không còn khung trống trong 7 ngày quanh ngày bạn chọn. Hãy thử một ngày khác."));
        return;
      }
      target.appendChild(el("p", "bk__msg", "Khung giờ trống gần nhất:"));
      var list = el("div", "bk__suggest");
      suggestions.forEach(function (s) {
        var b = el("button", "bk__chip", s.label);
        b.type = "button";
        b.addEventListener("click", function () {
          search.querySelector('[name="date"]').value = s.date;
          search.querySelector('[name="time"]').value = s.time;
          goDetails(s);
        });
        list.appendChild(b);
      });
      target.appendChild(list);
      list.querySelector("button").focus();
    }

    search.addEventListener("submit", function (e) {
      e.preventDefault();
      clearErrors(search);
      var result = search.querySelector("[data-result]");
      result.textContent = "";
      var btn = search.querySelector("[type=submit]");
      btn.disabled = true;
      post(box.dataset.checkUrl, searchData()).then(function (res) {
        if (!res.ok) { showErrors(search, res.errors); return; }
        if (res.available) goDetails({ date: res.date, time: res.time, label: res.label });
        else renderSuggestions(result, res.reason, res.suggestions);
      }).catch(function () {
        result.textContent = "";
        result.appendChild(el("p", "bk__msg bk__msg--warn", "Không kết nối được với hệ thống. Kiểm tra mạng rồi thử lại."));
      }).then(function () { btn.disabled = false; });
    });

    details.addEventListener("submit", function (e) {
      e.preventDefault();
      clearErrors(details);
      var result = details.querySelector("[data-result]");
      result.textContent = "";
      var data = searchData();
      data.date = chosen.date;
      data.time = chosen.time;
      var f = new FormData(details);
      ["name", "phone", "email", "note"].forEach(function (k) { data[k] = f.get(k) || ""; });
      var btn = details.querySelector("[type=submit]");
      btn.disabled = true;
      post(box.dataset.createUrl, data).then(function (res) {
        if (!res.ok) { showErrors(details, res.errors); return; }
        if (res.booked) {
          done.querySelector("[data-done]").textContent =
            "Cảm ơn " + res.name + ". NCT Tailor đã ghi nhận lịch hẹn " + res.label + " (" + res.service + ", " +
            res.people + " người). Tiệm sẽ liên hệ qua số điện thoại bạn để lại để xác nhận.";
          step(done);
          done.focus();
        } else {
          step(search);
          renderSuggestions(search.querySelector("[data-result]"), res.reason, res.suggestions);
        }
      }).catch(function () {
        result.appendChild(el("p", "bk__msg bk__msg--warn", "Không kết nối được với hệ thống. Kiểm tra mạng rồi thử lại."));
      }).then(function () { btn.disabled = false; });
    });

    details.querySelector("[data-back]").addEventListener("click", function () {
      step(search);
      search.querySelector('[name="time"]').focus();
    });

    done.querySelector("[data-restart]").addEventListener("click", function () {
      search.reset();
      details.reset();
      search.querySelector("[data-result]").textContent = "";
      step(search);
      search.querySelector('[name="date"]').focus();
    });
  });
})();
