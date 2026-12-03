/*
  NCT Tailor — trang chủ (không dùng thư viện).
  1. Carousel danh mục "hai trụ xoay": mũi tên phải → hai trụ xoay ra ngoài, ảnh phía trong
     nhô lên; mũi tên trái → xoay ngược lại. Không tự chạy.
  2. Video chuyển mùa: tuyết rơi (canvas), nút tạm dừng, ảnh thay thế khi video lỗi.
  3. Câu chuyện: vòng thước dây xoay theo cuộn, số chương cập nhật, ảnh trôi nhẹ.
     Thiết bị yếu hoặc bật giảm chuyển động: bỏ hiệu ứng cuộn, giữ bố cục tĩnh.
  4. Feedback: ảnh xếp thành quả cầu quanh dòng chữ, kéo để xoay theo hướng kéo,
     nhấn ảnh để phóng to, nhấn ra ngoài để ảnh thu về chỗ cũ.
*/
(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  var lowPower = (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 2) ||
    (navigator.connection && navigator.connection.saveData);

  function onVisible(el, callback) {
    if (!("IntersectionObserver" in window)) { callback(true); return; }
    new IntersectionObserver(function (entries) {
      // nhiều thay đổi có thể dồn vào một lần gọi: lấy trạng thái mới nhất
      callback(entries[entries.length - 1].isIntersecting);
    }, { rootMargin: "100px 0px" }).observe(el);
  }

  /* ---------------------------------------------------------- 1. carousel hai trụ */
  var stage = document.querySelector("[data-drums]");
  if (stage) {
    var drums = Array.prototype.slice.call(stage.querySelectorAll("[data-drum]"));
    var statusEl = stage.querySelector("[data-carousel-status]");
    var total = drums[0].querySelectorAll(".drum__card").length;
    var start = 0; // danh mục đang ở giữa — cả hai trụ cùng hiển thị (trái: chính diện, phải: chi tiết)

    // Khoảng cách vòng của ảnh i so với ảnh giữa: 0, ±1, ±2 …
    var slotOf = function (i, front) {
      var d = ((i - front) % total + total) % total;
      return d > total / 2 ? d - total : d;
    };

    var render = function () {
      drums.forEach(function (drum) {
        var front = start;
        drum.querySelectorAll(".drum__card").forEach(function (card) {
          var slot = slotOf(+card.getAttribute("data-i"), front);
          var prev = card.getAttribute("data-slot");
          // đi vòng từ phía sau bên này sang phía sau bên kia: đổi chỗ ngay, không bay qua giữa
          if (prev !== null && Math.abs(slot - prev) > 2) card.classList.add("is-wrapping");
          card.setAttribute("data-slot", String(slot));
          var isFront = slot === 0;
          card.setAttribute("aria-hidden", isFront ? "false" : "true");
          card.tabIndex = isFront ? 0 : -1;
        });
      });
      void stage.offsetWidth; // áp vị trí mới cho thẻ đi vòng trước khi bật lại hiệu ứng
      Array.prototype.forEach.call(stage.querySelectorAll(".is-wrapping"), function (c) {
        c.classList.remove("is-wrapping");
      });
      if (statusEl) {
        var name = drums[0].querySelector('[data-slot="0"] .drum__name');
        statusEl.textContent = name ? name.textContent : "";
      }
    };

    var move = function (step) {
      start = ((start + step) % total + total) % total;
      render();
    };

    stage.querySelector("[data-carousel-prev]").addEventListener("click", function () { move(-1); });
    stage.querySelector("[data-carousel-next]").addEventListener("click", function () { move(1); });

    // Nhấn ảnh mờ phía sau: xoay tới ảnh đó thay vì chuyển trang
    stage.addEventListener("click", function (event) {
      var card = event.target.closest(".drum__card");
      if (!card) return;
      var slot = +card.getAttribute("data-slot");
      if (slot !== 0) {
        event.preventDefault();
        move(slot);
      }
    });

    stage.addEventListener("keydown", function (event) {
      if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
        event.preventDefault();
        move(event.key === "ArrowLeft" ? -1 : 1);
      }
    });

    render();
  }

  /* ---------------------------------------------------------- 2. voyage */
  var voyage = document.querySelector("[data-voyage]");
  if (voyage) {
    var toggle = voyage.querySelector("[data-voyage-toggle]");
    var video = voyage.querySelector("video");
    var canvas = voyage.querySelector("[data-snow]");
    var paused = false;
    var visible = false;

    // --- tuyết rơi
    var snow = null;
    if (canvas && canvas.getContext) {
      var ctx = canvas.getContext("2d");
      var flakes = [];
      var running = false;
      var last = 0;

      var size = function () {
        var dpr = Math.min(window.devicePixelRatio || 1, 2);
        var w = canvas.clientWidth;
        var h = canvas.clientHeight;
        canvas.width = Math.round(w * dpr);
        canvas.height = Math.round(h * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        var count = Math.min(lowPower ? 80 : 200, Math.round((w * h) / 7000));
        flakes = [];
        for (var i = 0; i < count; i++) {
          var r = 0.6 + Math.random() * 2;
          flakes.push({
            x: Math.random() * w,
            y: Math.random() * h,
            r: r,
            vy: 0.25 + r * 0.32,
            phase: Math.random() * Math.PI * 2,
            sway: 0.2 + Math.random() * 0.5,
            a: 0.45 + Math.random() * 0.5
          });
        }
      };

      var draw = function (dt) {
        var w = canvas.clientWidth;
        var h = canvas.clientHeight;
        ctx.clearRect(0, 0, w, h);
        for (var i = 0; i < flakes.length; i++) {
          var f = flakes[i];
          if (dt) {
            f.phase += 0.012 * dt;
            f.y += f.vy * dt;
            f.x += (Math.sin(f.phase) * f.sway - 0.35) * dt; // gió nhẹ ngược hướng tàu
            if (f.y > h + 4) { f.y = -4; f.x = Math.random() * w; }
            if (f.x < -4) f.x = w + 4;
          }
          ctx.globalAlpha = f.a;
          ctx.beginPath();
          ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
          ctx.fillStyle = "#ffffff";
          ctx.fill();
        }
      };

      var loop = function (t) {
        if (!running) return;
        var dt = last ? Math.min((t - last) / 16.67, 3) : 1;
        last = t;
        draw(dt);
        window.requestAnimationFrame(loop);
      };

      snow = {
        start: function () {
          if (running || reduceMotion.matches) return;
          running = true;
          last = 0;
          window.requestAnimationFrame(loop);
        },
        stop: function () { running = false; }
      };

      size();
      draw(0); // khung tĩnh (dùng cho chế độ giảm chuyển động)
      window.addEventListener("resize", function () { size(); draw(0); });
    }

    var sync = function () {
      var play = visible && !paused;
      voyage.classList.toggle("is-offscreen", !visible);
      if (snow) { if (play) snow.start(); else snow.stop(); }
      if (video) {
        if (play) video.play().catch(function () {}); else video.pause();
      }
    };

    toggle.addEventListener("click", function () {
      paused = !paused;
      voyage.classList.toggle("is-paused", paused);
      toggle.setAttribute("aria-pressed", paused ? "true" : "false");
      sync();
    });

    if (video) {
      // Video lỗi: ẩn video, ảnh tĩnh thay thế (.voyage__fallback) hiện ra phía dưới.
      var hideVideo = function () { video.hidden = true; };
      video.addEventListener("error", hideVideo);
      Array.prototype.forEach.call(video.querySelectorAll("source"), function (s) {
        s.addEventListener("error", hideVideo);
      });
      if (reduceMotion.matches) {
        video.removeAttribute("autoplay");
        paused = true;
      }
    }

    onVisible(voyage, function (isVisible) {
      visible = isVisible;
      sync();
    });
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

    // Chuyển chương kiểu slide "bánh xe" (theo video mẫu):
    //  - đĩa lớn: ảnh mới xoay vào kèm nhòe chuyển động; đĩa nhỏ: xoay NGƯỢC chiều
    //  - chữ bên trái: chương cũ trượt lên và nhòe đi, chương mới trượt từ dưới lên
    //  - cuộn xuống = tới, cuộn lên = lùi (đảo chiều xoay và chiều trượt)
    var dialCenter = story.querySelector(".story__dial-center");
    var content = story.querySelector(".story__content");
    var stage = story.querySelector(".story");   // [data-story] là cả khối (gồm phần mở đầu)
    var current = -1;
    var EASE = "cubic-bezier(0.25, 0.8, 0.2, 1)";
    var canAnimate = function () { return !reduceMotion.matches && !!document.body.animate; };

    var spin = function (img, from, to, extra) {
      img.animate([
        { transform: "rotate(" + from + "deg) scale(" + extra + ")", filter: "blur(8px)", opacity: 0.4 },
        { transform: "rotate(0deg) scale(1)", filter: "blur(0)", opacity: 1 }
      ], { duration: 1100, easing: EASE });
    };

    var setChapter = function (i) {
      if (i === current) return;
      var animate = current !== -1 && canAnimate();
      var dir = i > current ? 1 : -1;
      var prev = chapters[current];
      var next = chapters[i];
      current = i;
      var n = next.getAttribute("data-chapter");
      tapeNum.textContent = "0" + n;
      tapeLabel.textContent = next.getAttribute("data-chapter-title");

      story.querySelectorAll("[data-story-bg]").forEach(function (img) {
        var on = img.getAttribute("data-story-bg") === n;
        img.classList.toggle("is-active", on);
        if (!animate || !on) return;
        if (img.classList.contains("story__window-img")) spin(img, -dir * 200, 0, 1.15);
        else if (img.classList.contains("story__lens-img")) spin(img, dir * 260, 0, 1.1);
      });

      chapters.forEach(function (c) { c.classList.toggle("is-current", c === next); });
      if (!animate) return;
      var body = function (c) { return c.querySelector(".chapter__body"); };
      if (prev && stage.classList.contains("is-pinned")) {
        prev.classList.add("is-leaving");
        var out = body(prev).animate([
          { transform: "translateY(0)", filter: "blur(0)", opacity: 1 },
          { transform: "translateY(" + (-dir * 90) + "px)", filter: "blur(10px)", opacity: 0 }
        ], { duration: 520, easing: "cubic-bezier(0.5, 0, 0.75, 0)" });
        prev.style.visibility = "visible";
        out.onfinish = function () { prev.style.visibility = ""; prev.classList.remove("is-leaving"); };
        body(next).animate([
          { transform: "translateY(" + (dir * 120) + "px)", filter: "blur(12px)", opacity: 0 },
          { transform: "translateY(0)", filter: "blur(0)", opacity: 1 }
        ], { duration: 900, delay: 160, easing: EASE, fill: "backwards" });
      }
      dialCenter.animate([
        { transform: "translateY(calc(-50% + " + (dir * 60) + "px))", opacity: 0, filter: "blur(10px)" },
        { transform: "translateY(-50%)", opacity: 1, filter: "blur(0)" }
      ], { duration: 850, delay: 120, easing: EASE, fill: "backwards" });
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

      chapters.forEach(function (c) { revealer.observe(c); });
    } else {
      chapters.forEach(function (c) { c.classList.add("is-visible"); });
    }

    // Máy tính: ghim; chương = vị trí cuộn trong khối (mỗi chương 85vh).
    // Điện thoại: không ghim; chương = khối chữ gần giữa màn hình nhất.
    var desktop = window.matchMedia("(min-width: 861px)");
    var bodies = chapters.map(function (c) { return c.querySelector(".chapter__body") || c; });
    var syncTicking = false;
    var syncChapter = function () {
      syncTicking = false;
      var best = 0;
      if (stage.classList.contains("is-pinned")) {
        var stepPx = window.innerHeight * 0.85;
        var passed = -content.getBoundingClientRect().top;
        best = Math.max(0, Math.min(chapters.length - 1, Math.floor((passed + stepPx * 0.5) / stepPx)));
      } else {
        var mid = window.innerHeight / 2;
        var bestDist = Infinity;
        bodies.forEach(function (b, i) {
          var r = b.getBoundingClientRect();
          var dist = Math.abs(r.top + r.height / 2 - mid);
          if (dist < bestDist) { bestDist = dist; best = i; }
        });
      }
      setChapter(best);
    };
    var applyMode = function () {
      stage.classList.toggle("is-pinned", desktop.matches);
      content.style.setProperty("--n", chapters.length);
      syncChapter();
    };
    var onSyncScroll = function () {
      if (!syncTicking) {
        syncTicking = true;
        window.requestAnimationFrame(syncChapter);
      }
    };
    window.addEventListener("scroll", onSyncScroll, { passive: true });
    window.addEventListener("resize", onSyncScroll);
    if (desktop.addEventListener) desktop.addEventListener("change", applyMode);
    applyMode();

    var update = function () {
      ticking = false;
      var rect = story.getBoundingClientRect();
      var vh = window.innerHeight;
      var progress = Math.min(1, Math.max(0, (vh - rect.top) / (rect.height + vh)));
      media.forEach(function (el) {
        var r = el.getBoundingClientRect();
        var center = Math.max(-1, Math.min(1, (r.top + r.height / 2 - vh / 2) / vh));
        el.style.setProperty("--py", (center * -18).toFixed(1) + "px");
      });
    };

    var onScroll = function () {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(update);
      }
    };

    if (!reduceMotion.matches && !lowPower) {
      window.addEventListener("scroll", onScroll, { passive: true });
      window.addEventListener("resize", onScroll);
      update();
    }
  }

  /* ---------------------------------------------------------- 4. globe + zoom */
  var globe = document.querySelector("[data-globe]");
  if (globe) {
    var items = Array.prototype.slice.call(globe.querySelectorAll("[data-tile]"));
    var n = items.length;
    var GOLDEN = Math.PI * (3 - Math.sqrt(5));
    var IDLE = reduceMotion.matches ? 0 : 0.0016;   // rad / khung hình (~5.5°/giây)
    var DRAG = 0.0042;                              // rad / px kéo
    var MAX_V = 0.045;

    // Phân bố đều các ảnh trên mặt cầu (Fibonacci sphere)
    var points = items.map(function (_, i) {
      var y = 1 - 2 * (i + 0.5) / n;
      var r = Math.sqrt(1 - y * y);
      var t = GOLDEN * i;
      return { x: Math.cos(t) * r, y: y, z: Math.sin(t) * r };
    });

    var rotX = -0.32;
    var rotY = 0.4;
    var velX = 0;
    var velY = -IDLE;
    var idleX = 0;
    var idleY = -IDLE;      // hướng tự xoay; đổi theo hướng người dùng kéo gần nhất
    var dragging = false;
    var moved = 0;
    var suppressClick = false;
    var lastX = 0;
    var lastY = 0;
    var lastT = 0;
    var hoverSlow = 1;
    var frozen = false;     // dừng khi đang xem ảnh phóng to
    var inView = false;
    var rafId = 0;
    var prevT = 0;

    var layout = function () {
      var w = globe.clientWidth;
      var h = globe.clientHeight;
      var rx = Math.min(w * 0.44, h * 0.78);
      var ry = h * 0.39;
      var persp = rx * 3.2;
      var cx = Math.cos(rotX), sx = Math.sin(rotX);
      var cy = Math.cos(rotY), sy = Math.sin(rotY);
      for (var i = 0; i < n; i++) {
        var p = points[i];
        var x1 = p.x * cy - p.z * sy;
        var z1 = p.x * sy + p.z * cy;
        var y2 = p.y * cx - z1 * sx;
        var z2 = p.y * sx + z1 * cx;
        var depth = (z2 + 1) / 2;                       // 0 = phía sau, 1 = phía trước
        var k = persp / (persp - z2 * rx);
        var s = k * (0.5 + 0.5 * depth);
        var el = items[i];
        el.style.transform = "translate(-50%, -50%) translate3d(" + (x1 * rx * k).toFixed(1) + "px," +
          (y2 * ry * k).toFixed(1) + "px,0) scale(" + s.toFixed(3) + ")";
        // nửa trước rõ nét, nửa sau mờ dần để tạo chiều sâu
        el.style.opacity = (depth >= 0.5 ? 1 : 0.18 + depth * 1.64).toFixed(3);
        el.style.zIndex = String(Math.round(depth * 400));
      }
    };

    var tick = function (t) {
      rafId = 0;
      var dt = prevT ? Math.min((t - prevT) / 16.67, 3) : 1;
      prevT = t;
      if (!dragging && !frozen) {
        // quán tính sau khi thả, rồi trở về tốc độ tự xoay chậm theo hướng vừa kéo
        var ease = reduceMotion.matches ? 1 : 0.025 * dt;
        velX += (idleX * hoverSlow - velX) * ease;
        velY += (idleY * hoverSlow - velY) * ease;
        rotX += velX * dt;
        rotY += velY * dt;
      }
      layout();
      if (inView && (!reduceMotion.matches || dragging)) rafId = window.requestAnimationFrame(tick);
    };

    var kick = function () {
      if (!rafId) { prevT = 0; rafId = window.requestAnimationFrame(tick); }
    };

    var setIdleFrom = function (vx, vy) {
      var len = Math.sqrt(vx * vx + vy * vy);
      if (len > 0.0004) {
        idleX = (vx / len) * IDLE;
        idleY = (vy / len) * IDLE;
      }
    };

    globe.addEventListener("pointerdown", function (event) {
      if (event.button !== 0 && event.pointerType === "mouse") return;
      dragging = true;
      moved = 0;
      lastX = event.clientX;
      lastY = event.clientY;
      lastT = performance.now();
      velX = 0;
      velY = 0;
      kick();
    });

    globe.addEventListener("pointermove", function (event) {
      if (!dragging) {
        return;
      }
      var dx = event.clientX - lastX;
      var dy = event.clientY - lastY;
      moved += Math.abs(dx) + Math.abs(dy);
      if (moved > 6 && !globe.classList.contains("is-dragging")) {
        globe.classList.add("is-dragging");
        try { globe.setPointerCapture(event.pointerId); } catch (e) { /* bỏ qua */ }
      }
      var now = performance.now();
      var frames = Math.max((now - lastT) / 16.67, 0.5);
      rotY -= dx * DRAG;
      rotX -= dy * DRAG;
      velY = Math.max(-MAX_V, Math.min(MAX_V, (-dx * DRAG) / frames));
      velX = Math.max(-MAX_V, Math.min(MAX_V, (-dy * DRAG) / frames));
      lastX = event.clientX;
      lastY = event.clientY;
      lastT = now;
      if (reduceMotion.matches) layout();
    });

    var endDrag = function () {
      if (!dragging) return;
      dragging = false;
      if (moved > 6) {
        suppressClick = true;
        setIdleFrom(velX, velY);
        window.setTimeout(function () { suppressClick = false; }, 0);
      }
      globe.classList.remove("is-dragging");
      if (reduceMotion.matches) { velX = 0; velY = 0; }
      kick();
    };

    globe.addEventListener("pointerup", endDrag);
    globe.addEventListener("pointercancel", endDrag);
    globe.addEventListener("lostpointercapture", endDrag);

    // Chặn cú "click" sinh ra sau khi kéo
    globe.addEventListener("click", function (event) {
      if (suppressClick) {
        event.preventDefault();
        event.stopPropagation();
        suppressClick = false;
      }
    }, true);

    // Rê chuột lên một ảnh: cầu xoay chậm lại để dễ chọn
    globe.addEventListener("pointerover", function (event) {
      hoverSlow = event.target.closest("[data-tile]") ? 0.35 : 1;
    });
    globe.addEventListener("pointerleave", function () { hoverSlow = 1; });

    // Bàn phím: mũi tên để xoay
    globe.addEventListener("keydown", function (event) {
      var map = { ArrowLeft: [0, 0.02], ArrowRight: [0, -0.02], ArrowUp: [0.02, 0], ArrowDown: [-0.02, 0] };
      var v = map[event.key];
      if (!v) return;
      {
        event.preventDefault();
        if (reduceMotion.matches) {
          rotX += v[0] * 6;
          rotY += v[1] * 6;
          layout();
        } else {
          velX += v[0];
          velY += v[1];
          setIdleFrom(v[0], v[1]);
          kick();
        }
      }
    });

    globe.addEventListener("focusin", function () { hoverSlow = 0.35; });
    globe.addEventListener("focusout", function () { hoverSlow = 1; });

    window.addEventListener("resize", layout);
    layout();
    onVisible(globe, function (isVisible) {
      inView = isVisible;
      if (isVisible) kick();
    });

    // --- phóng to ảnh
    var zoom = document.getElementById("zoom");
    if (zoom && typeof zoom.showModal === "function") {
      var zImg = zoom.querySelector("[data-zoom-img]");
      var zQuote = zoom.querySelector("[data-zoom-quote]");
      var zName = zoom.querySelector("[data-zoom-name]");
      var zPh = zoom.querySelector("[data-zoom-ph]");
      var current = null;
      var animating = false;
      var DURATION = reduceMotion.matches ? 0 : 560;

      var fitSize = function (tileImg, tileRect) {
        var ratio = (tileImg.naturalWidth && tileImg.naturalHeight)
          ? tileImg.naturalWidth / tileImg.naturalHeight
          : tileRect.width / tileRect.height;
        var maxW = Math.min(window.innerWidth * 0.92, 1000);
        var maxH = window.innerHeight * 0.72;
        var w = maxW;
        var h = w / ratio;
        if (h > maxH) { h = maxH; w = h * ratio; }
        return { w: w, h: h };
      };

      var fromTile = function (tileRect) {
        var r = zImg.getBoundingClientRect();
        return "translate(" + (tileRect.left - r.left) + "px," + (tileRect.top - r.top) + "px) scale(" +
          (tileRect.width / r.width) + "," + (tileRect.height / r.height) + ")";
      };

      var open = function (button) {
        if (animating) return;
        current = button;
        frozen = true;
        var tileImg = button.querySelector("img");
        var tileRect = button.getBoundingClientRect();
        var size = fitSize(tileImg, tileRect);
        zImg.src = tileImg.currentSrc || tileImg.src;
        zImg.alt = tileImg.alt;
        zImg.style.width = size.w + "px";
        zImg.style.height = size.h + "px";
        zQuote.textContent = button.getAttribute("data-quote") || "Lời nhận xét của khách hàng sẽ được cập nhật.";
        zName.textContent = button.getAttribute("data-name") || "Tên khách hàng";
        var ph = button.getAttribute("data-placeholder");
        zPh.textContent = ph ? "Ảnh tạm. Ảnh chính thức: " + ph : "";
        zoom.showModal();
        document.body.classList.add("is-locked");
        button.style.visibility = "hidden";
        if (DURATION) {
          animating = true;
          zImg.animate([{ transform: fromTile(tileRect) }, { transform: "none" }], {
            duration: DURATION, easing: "cubic-bezier(0.16, 1, 0.3, 1)"
          }).onfinish = function () { animating = false; };
        }
        window.requestAnimationFrame(function () { zoom.classList.add("is-shown"); });
      };

      var close = function () {
        if (!current || animating) return;
        var button = current;
        zoom.classList.remove("is-shown");
        var anim = null;
        var finish = function () {
          if (anim) anim.cancel(); // bỏ trạng thái "fill" để lần mở sau bắt đầu sạch
          zoom.close();
          button.style.visibility = "";
          document.body.classList.remove("is-locked");
          current = null;
          animating = false;
          frozen = false;
          button.focus({ preventScroll: true });
          kick();
        };
        if (DURATION) {
          animating = true;
          anim = zImg.animate([{ transform: "none" }, { transform: fromTile(button.getBoundingClientRect()) }], {
            duration: DURATION * 0.85, easing: "cubic-bezier(0.65, 0, 0.35, 1)", fill: "forwards"
          });
          anim.onfinish = finish;
        } else {
          finish();
        }
      };

      items.forEach(function (item) {
        var button = item.querySelector(".voices__tile");
        button.addEventListener("click", function () { open(button); });
      });

      // Nhấn vùng ngoài ảnh (và ngoài chú thích) để thu ảnh về
      zoom.addEventListener("click", function (event) {
        if (event.target === zImg || event.target.closest("[data-zoom-caption]")) return;
        close();
      });
      zoom.querySelector("[data-zoom-close]").addEventListener("click", function (event) {
        event.stopPropagation();
        close();
      });
      zoom.addEventListener("cancel", function (event) {
        event.preventDefault(); // Esc: chạy hiệu ứng thu về thay vì đóng ngay
        close();
      });
    }
  }
})();
