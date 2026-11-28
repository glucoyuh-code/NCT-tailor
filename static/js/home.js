/*
  NCT Tailor — trang chủ.
  1. Carousel danh mục: 2 thẻ, mũi tên tiến/lùi 1 thẻ, vòng tròn 5 mục, không tự chạy.
  2. Phim con thuyền: nút tạm dừng / phát (cả <video> thật và cảnh CSS tạm).
  3. Câu chuyện: vòng thước dây xoay theo cuộn, số chương cập nhật, ảnh trôi nhẹ.
  4. Lightbox cho thư viện phản hồi khách hàng.
*/
(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  /* ---------------------------------------------------------- 1. carousel */
  var stage = document.querySelector("[data-carousel]");
  if (stage) {
    var cards = Array.prototype.slice.call(stage.querySelectorAll(".cat"));
    var countEl = stage.querySelector("[data-carousel-count]");
    var total = cards.length;
    var start = 0;
    var busy = false;

    var render = function () {
      var right = (start + 1) % total;
      cards.forEach(function (card, i) {
        var pos = i === start ? "left" : i === right ? "right" : "off";
        card.setAttribute("data-pos", pos);
        var hidden = pos === "off";
        card.setAttribute("aria-hidden", hidden ? "true" : "false");
        if ("inert" in card) card.inert = hidden;
        card.querySelectorAll("a").forEach(function (a) {
          if (hidden) a.setAttribute("tabindex", "-1"); else a.removeAttribute("tabindex");
        });
      });
      if (countEl) countEl.textContent = (start + 1) + "–" + (right + 1);
    };

    var move = function (step) {
      if (busy) return;
      var next = (start + step + total) % total;
      if (reduceMotion.matches) {
        start = next;
        render();
        return;
      }
      busy = true;
      var shift = step > 0 ? "-28px" : "28px";
      var visible = cards.filter(function (c) { return c.getAttribute("data-pos") !== "off"; });
      visible.forEach(function (c) {
        c.style.setProperty("--shift", shift);
        c.classList.add("is-out");
      });
      window.setTimeout(function () {
        visible.forEach(function (c) { c.classList.remove("is-out"); });
        start = next;
        render();
        var incoming = cards.filter(function (c) { return c.getAttribute("data-pos") !== "off"; });
        incoming.forEach(function (c, i) {
          c.style.setProperty("--shift", shift);
          c.classList.add("is-enter");
          // nối tiếp nhẹ giữa thẻ trái và phải
          c.style.transitionDelay = (i * 0.08) + "s";
        });
        void stage.offsetWidth; // reflow để transition chạy
        incoming.forEach(function (c) { c.classList.remove("is-enter"); });
        window.setTimeout(function () {
          incoming.forEach(function (c) { c.style.transitionDelay = ""; });
          busy = false;
        }, 800);
      }, 380);
    };

    stage.querySelector("[data-carousel-prev]").addEventListener("click", function () { move(-1); });
    stage.querySelector("[data-carousel-next]").addEventListener("click", function () { move(1); });
    stage.addEventListener("keydown", function (event) {
      if (event.target.closest("a, button") && (event.key === "ArrowLeft" || event.key === "ArrowRight")) {
        event.preventDefault();
        move(event.key === "ArrowLeft" ? -1 : 1);
      }
    });
    render();
  }

  /* ---------------------------------------------------------- 2. voyage film */
  var voyage = document.querySelector("[data-voyage]");
  if (voyage) {
    var toggle = voyage.querySelector("[data-voyage-toggle]");
    var video = voyage.querySelector("video");

    var setPaused = function (paused) {
      voyage.classList.toggle("is-paused", paused);
      toggle.setAttribute("aria-pressed", paused ? "true" : "false");
      if (video) {
        if (paused) video.pause();
        else video.play().catch(function () {});
      }
    };

    toggle.addEventListener("click", function () {
      setPaused(!voyage.classList.contains("is-paused"));
    });

    if (video) {
      // Video lỗi hoặc không tải được: ẩn video, poster của section vẫn hiển thị.
      video.addEventListener("error", function () { video.hidden = true; }, true);
      if (reduceMotion.matches) {
        video.removeAttribute("autoplay");
        video.pause();
        setPaused(true);
      }
    }

    // Tạm dừng khi ra khỏi màn hình để tiết kiệm CPU
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        var visible = entries[0].isIntersecting;
        voyage.classList.toggle("is-offscreen", !visible);
        if (video && !voyage.classList.contains("is-paused")) {
          if (visible) video.play().catch(function () {}); else video.pause();
        }
      }).observe(voyage);
    }
  }

  /* ---------------------------------------------------------- 3. story */
  var story = document.querySelector("[data-story]");
  if (story) {
    var chapters = Array.prototype.slice.call(story.querySelectorAll(".chapter"));
    var tape = story.querySelector("[data-tape]");
    var tapeNum = story.querySelector("[data-tape-num]");
    var tapeLabel = story.querySelector("[data-tape-label]");
    var media = Array.prototype.slice.call(story.querySelectorAll("[data-parallax]"));
    var ticking = false;

    var setChapter = function (chapter) {
      var n = chapter.getAttribute("data-chapter");
      if (tapeNum.textContent === "0" + n) return;
      tapeNum.textContent = "0" + n;
      tapeLabel.textContent = chapter.getAttribute("data-chapter-title");
    };

    if ("IntersectionObserver" in window) {
      var revealer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            revealer.unobserve(entry.target);
          }
        });
      }, { rootMargin: "0px 0px -15% 0px" });

      var active = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) setChapter(entry.target);
        });
      }, { rootMargin: "-45% 0px -45% 0px" });

      chapters.forEach(function (c) {
        revealer.observe(c);
        active.observe(c);
      });
    } else {
      chapters.forEach(function (c) { c.classList.add("is-visible"); });
    }

    var update = function () {
      ticking = false;
      var rect = story.getBoundingClientRect();
      var vh = window.innerHeight;
      var progress = Math.min(1, Math.max(0, (vh - rect.top) / (rect.height + vh)));
      // Thước dây quay khoảng 1/3 vòng qua toàn section
      tape.style.setProperty("--turn", (-130 * progress).toFixed(2) + "deg");
      media.forEach(function (el) {
        var r = el.getBoundingClientRect();
        var center = Math.max(-1, Math.min(1, (r.top + r.height / 2 - vh / 2) / vh)); // -1..1
        el.style.setProperty("--py", (center * -18).toFixed(1) + "px");
      });
    };

    var onScroll = function () {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(update);
      }
    };

    if (!reduceMotion.matches) {
      window.addEventListener("scroll", onScroll, { passive: true });
      window.addEventListener("resize", onScroll);
      update();
    }
  }

  /* ---------------------------------------------------------- 4. lightbox */
  var lightbox = document.getElementById("lightbox");
  var openers = Array.prototype.slice.call(document.querySelectorAll("[data-lightbox-index]"));
  if (lightbox && openers.length && typeof lightbox.showModal === "function") {
    var img = lightbox.querySelector("[data-lightbox-img]");
    var quote = lightbox.querySelector("[data-lightbox-quote]");
    var name = lightbox.querySelector("[data-lightbox-name]");
    var count = lightbox.querySelector("[data-lightbox-count]");
    var current = 0;
    var trigger = null;

    var show = function (i) {
      current = (i + openers.length) % openers.length;
      var item = openers[current].closest(".masonry__item");
      var source = item.querySelector("img");
      img.src = source.currentSrc || source.src;
      img.alt = source.alt;
      quote.textContent = item.querySelector(".masonry__quote").textContent.trim();
      name.textContent = item.querySelector(".masonry__name").textContent.trim();
      count.textContent = (current + 1) + " / " + openers.length;
    };

    openers.forEach(function (button, i) {
      button.addEventListener("click", function () {
        trigger = button;
        show(i);
        lightbox.showModal();
        document.body.classList.add("is-locked");
      });
    });

    lightbox.querySelector("[data-lightbox-prev]").addEventListener("click", function () { show(current - 1); });
    lightbox.querySelector("[data-lightbox-next]").addEventListener("click", function () { show(current + 1); });
    lightbox.querySelector("[data-lightbox-close]").addEventListener("click", function () { lightbox.close(); });

    lightbox.addEventListener("keydown", function (event) {
      if (event.key === "ArrowLeft") show(current - 1);
      if (event.key === "ArrowRight") show(current + 1);
    });

    // Bấm ra vùng tối ngoài ảnh để đóng
    lightbox.addEventListener("click", function (event) {
      if (event.target === lightbox || event.target.classList.contains("lightbox__inner")) lightbox.close();
    });

    lightbox.addEventListener("close", function () {
      document.body.classList.remove("is-locked");
      if (trigger) trigger.focus();
    });
  }
})();
