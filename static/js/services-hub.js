/*
  Trang tổng Dịch vụ — section "Our Services".
  Desktop: khung được ghim (CSS sticky); mỗi dịch vụ có một mốc cuộn (.nh-step).
  IntersectionObserver báo mốc nào đang đi qua giữa màn hình → đổi dịch vụ đang chọn.
  Không nghe sự kiện wheel/touch, không preventDefault: trang cuộn hoàn toàn tự nhiên.
  Điện thoại (≤ 900px): danh sách xếp dọc, script không làm gì.
*/
(function () {
  "use strict";

  var section = document.querySelector("[data-services]");
  if (!section || !("IntersectionObserver" in window)) return;

  var items = section.querySelectorAll(".nh-item");
  var images = section.querySelectorAll(".nh-stage__img");
  var panels = section.querySelectorAll(".nh-panel__item");
  var steps = section.querySelectorAll(".nh-step");
  var current = section.querySelector("[data-current]");
  var progress = section.querySelector("[data-progress]");
  var count = items.length;
  var desktop = window.matchMedia("(min-width: 901px)");
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  var active = 0;
  var cleanupTimer = null;

  function setActive(index) {
    if (index === active || index < 0 || index >= count) return;
    var previous = active;
    active = index;

    items.forEach(function (el, i) { el.classList.toggle("is-active", i === index); });

    panels.forEach(function (el, i) {
      var on = i === index;
      el.classList.toggle("is-active", on);
      var link = el.querySelector("a");
      if (link) link.tabIndex = on ? 0 : -1;
    });

    // Ảnh cũ giữ nguyên bên dưới trong lúc ảnh mới "kéo màn" lên, rồi mới ẩn.
    images.forEach(function (el, i) {
      el.classList.toggle("is-active", i === index);
      el.classList.toggle("was-active", i === previous);
    });
    clearTimeout(cleanupTimer);
    cleanupTimer = setTimeout(function () {
      images.forEach(function (el) { el.classList.remove("was-active"); });
    }, reduced.matches ? 0 : 850);

    if (current) current.textContent = String(index + 1).padStart(2, "0");
    if (progress) progress.style.transform = "scaleX(" + (index + 1) / count + ")";
  }

  // Mốc nào cắt đường ngang giữa màn hình thì dịch vụ đó được chọn.
  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) setActive(Number(entry.target.dataset.index));
    });
  }, { rootMargin: "-50% 0px -50% 0px", threshold: 0 });

  function enable() {
    steps.forEach(function (s) { observer.observe(s); });
  }

  function disable() {
    observer.disconnect();
  }

  if (desktop.matches) enable();
  desktop.addEventListener("change", function (e) { e.matches ? enable() : disable(); });

  // Bấm tên dịch vụ: cuộn tới mốc của dịch vụ đó (desktop). Điện thoại: neo bình thường.
  section.addEventListener("click", function (event) {
    var link = event.target.closest("[data-step]");
    if (!link || !desktop.matches) return;
    var step = steps[Number(link.dataset.step)];
    if (!step) return;
    event.preventDefault();
    var rect = step.getBoundingClientRect();
    var target = window.scrollY + rect.top + rect.height / 2 - window.innerHeight / 2;
    window.scrollTo({ top: target, behavior: reduced.matches ? "auto" : "smooth" });
    setActive(Number(link.dataset.step));
  });
})();

/*
  Hero trang Dịch vụ: khi cuộn, ảnh trôi với tốc độ khác nhau (data-hub-parallax = hệ số),
  dòng chữ lớn giãn nhẹ. Chỉ chạy khi hero còn trên màn hình; tắt khi bật giảm chuyển động.
*/
(function () {
  "use strict";

  var hero = document.querySelector("[data-hub-hero]");
  if (!hero || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  var layers = Array.prototype.slice.call(hero.querySelectorAll("[data-hub-parallax]"));
  var title = hero.querySelector("[data-hub-title]");
  var ticking = false;
  var visible = true;

  function update() {
    ticking = false;
    var y = Math.max(0, window.scrollY - hero.offsetTop);
    layers.forEach(function (el) {
      el.style.setProperty("--hub-y", (y * Number(el.dataset.hubParallax)).toFixed(1) + "px");
    });
    if (title) {
      var p = Math.min(1, y / hero.offsetHeight);
      title.style.transform = "translate3d(0," + (y * 0.18).toFixed(1) + "px,0)";
      title.style.opacity = String(1 - p * 0.6);
    }
  }

  function onScroll() {
    if (!visible || ticking) return;
    ticking = true;
    window.requestAnimationFrame(update);
  }

  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[entries.length - 1].isIntersecting;
      if (visible) onScroll();
    }).observe(hero);
  }

  window.addEventListener("scroll", onScroll, { passive: true });
  update();
})();
