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

  /* ---------------------------------------------------------- 3. story (reel 4 cảnh) */
  // Khối được ghim; tiến độ cuộn chia đều cho 4 cảnh. Mỗi cảnh có t (0 → 1):
  // hiện dần ở đầu, ẩn dần (kèm nhòe) ở cuối; các phần tử bên trong chuyển động theo t.
  var reel = document.querySelector("[data-reel]");
  if (reel) {
    var scenes = Array.prototype.slice.call(reel.querySelectorAll("[data-scene]"));
    var clamp = function (v, a, b) { return Math.min(b, Math.max(a, v)); };
    var seg = function (t, a, b) { return clamp((t - a) / (b - a), 0, 1); };          // t trong đoạn [a, b] → 0..1
    var ease = function (x) { return 1 - Math.pow(1 - x, 3); };                         // easeOutCubic
    var easeIn = function (x) { return x * x * x; };
    var mix = function (a, b, x) { return a + (b - a) * x; };


    // cảnh khối cầu: thứ tự hiện (xáo trộn) và độ sâu lệch của từng ảnh
    var APPEAR = [6, 2, 9, 4, 11, 0, 3, 8, 10, 5, 1, 7];
    var DEPTH = [-60, 40, -20, 70, 20, -80, 50, -40, 60, -10, -70, 30];
    var q = function (scene, sel) { return Array.prototype.slice.call(scene.querySelectorAll(sel)); };
    var parts = scenes.map(function (sc) {
      return {
        el: sc, kind: sc.getAttribute("data-scene"),
        fx: q(sc, "[data-fx]"), floats: q(sc, "[data-float]"), tiles: q(sc, "[data-tile]"),
        piece: sc.querySelector("[data-piece]"), halves: q(sc, "[data-half]"),
        cards: q(sc, "[data-card]"), cta: sc.querySelector("[data-cta]"),
        jimgs: q(sc, "[data-jimg]"), jcopy: sc.querySelector("[data-jcopy]")
      };
    });
    var floor = reel.querySelector(".reel__floor");
    // tâm từng ô lưới so với tâm màn hình (không bị transform ảnh hưởng: dùng offsetLeft/Top)
    var measureGrid = function () {
      parts.forEach(function (p) {
        if (!p.tiles.length) return;
        var grid = p.tiles[0].parentElement;
        var gw = grid.offsetWidth, gh = grid.offsetHeight;
        p.base = p.tiles.map(function (tl) {
          return [tl.offsetLeft + tl.offsetWidth / 2 - gw / 2, tl.offsetTop + tl.offsetHeight / 2 - gh / 2];
        });
      });
    };

    var blurOut = function (el, x, dy) {   // x: 0 → 1 rời cảnh
      el.style.opacity = (1 - x).toFixed(3);
      el.style.filter = x > 0.001 ? "blur(" + (x * 12).toFixed(1) + "px)" : "";
      el.style.transform = "translateY(" + (-(dy || 80) * x).toFixed(1) + "px)";
    };
    var blurIn = function (el, x, dy) {    // x: 0 → 1 vào cảnh
      el.style.opacity = x.toFixed(3);
      el.style.filter = x < 0.999 ? "blur(" + ((1 - x) * 12).toFixed(1) + "px)" : "";
      el.style.transform = "translateY(" + ((dy || 80) * (1 - x)).toFixed(1) + "px)";
    };

    var render = {
      float: function (p, t) {
        var vh = window.innerHeight * (window.innerWidth < 720 ? 0.45 : 1);
        p.floats.forEach(function (img, i) {
          var speed = [0.55, 0.85, 1.25, 0.7, 1.05][i % 5];
          img.style.transform = "translateY(" + ((0.35 - t) * vh * speed).toFixed(1) + "px)";
        });
        var out = ease(seg(t, 0.72, 1));
        p.fx.forEach(function (el) { blurOut(el, out, 120); });
      },
      journey: function (p, t) {
        // trang trôi lên như cuộn bình thường; mỗi ảnh hiện bằng cách mở ngang từ một vệt dọc ở giữa
        var vh = window.innerHeight;
        var drift = function (speed) { return (0.3 - t) * vh * speed * 0.7; };
        if (p.jcopy) {
          var cIn = ease(seg(t, 0, 0.18));
          p.jcopy.style.opacity = cIn.toFixed(3);
          p.jcopy.style.transform = "translate3d(0," + (drift(0.9) + (1 - cIn) * 60).toFixed(1) + "px,0)";
        }
        var starts = [0.04, 0.2, 0.5];
        var speeds = [1.05, 0.8, 1.7];
        p.jimgs.forEach(function (img, i) {
          var open = ease(seg(t, starts[i], starts[i] + 0.2));
          var side = ((1 - open) * 46).toFixed(2);
          img.style.opacity = Math.min(1, open * 3).toFixed(3);
          img.style.clipPath = open < 0.999 ? "inset(0 " + side + "% 0 " + side + "%)" : "";
          img.style.transform = "translate3d(0," + drift(speeds[i]).toFixed(1) + "px,0) scale(" + mix(1.08, 1, open).toFixed(3) + ")";
        });
      },
      grid: function (p, t) {
        // 1) 0 → 0.18: tiêu đề hiện (nhòe → rõ) giữa nền tối
        // 2) 0.12 → 0.42: 12 ảnh hiện dần từ phía sau, thành khối cầu nhỏ quanh tiêu đề (ảnh nghiêng theo mặt cầu)
        // 3) 0.42 → 0.78: khối cầu tản dần ra thành lưới phẳng 4 × 3 phủ kín màn hình
        // 4) 0.84 → 1: cả lưới và tiêu đề trôi lên khỏi màn hình
        var vw = window.innerWidth, vh = window.innerHeight;
        var R = Math.min(vw, vh) * 0.9;
        var up = easeIn(seg(t, 0.86, 1));
        var spread = ease(seg(t, 0.52, 0.82));
        p.tiles.forEach(function (tile, i) {
          var base = p.base[i];
          if (!base) return;
          var col = i % 4, row = Math.floor(i / 4);
          // từng ảnh hiện riêng lẻ theo thứ tự xáo trộn, rải trên một quãng dài (không hiện cùng lúc)
          var k = APPEAR[i];
          var grow = ease(seg(t, 0.1 + k * 0.03, 0.26 + k * 0.03));
          // mặt cầu rất nhẹ: chỉ hơi nghiêng ở rìa, mỗi ảnh lệch sâu khác nhau cho tự nhiên
          var A = (col - 1.5) * 11 * (1 - spread), B = (row - 1) * 9 * (1 - spread);
          var X = -base[0] * 0.38 * (1 - spread);                         // gom vào giữa
          var Y = -base[1] * 0.3 * (1 - spread) - up * vh * 1.1;
          var S = mix(mix(0.3, 0.56, grow), 1, spread);
          var Z = -R + DEPTH[i] * (1 - spread) - (1 - grow) * 700;          // từ sâu phía sau tiến lên
          tile.style.opacity = grow.toFixed(3);
          tile.style.transform = "translate3d(" + X.toFixed(1) + "px," + Y.toFixed(1) + "px," + Z.toFixed(0) + "px)" +
            " rotateY(" + A.toFixed(2) + "deg) rotateX(" + (-B).toFixed(2) + "deg)" +
            " translateZ(" + R.toFixed(0) + "px) scale(" + S.toFixed(3) + ")";
        });
        p.el.style.setProperty("--dim", ease(seg(t, 0.3, 0.6)).toFixed(3));
        p.fx.forEach(function (el) {
          blurIn(el, ease(seg(t, 0, 0.18)), 40);
          if (up > 0) { el.style.transform = "translateY(" + (-up * vh * 1.1).toFixed(1) + "px)"; el.style.filter = ""; }
        });
      },
      spot: function (p, t) {
        var inT = ease(seg(t, 0, 0.45));
        var out = easeIn(seg(t, 0.74, 1));
        var vh = window.innerHeight;
        // ảnh tiến lại gần rồi trôi lên khỏi khung (như máy quay hạ xuống)
        p.piece.style.transform = "translateX(-50%) translateY(" + (mix(0.18, 0, inT) * vh - out * vh * 0.75).toFixed(1) + "px) scale(" + mix(0.62, 1.08, ease(seg(t, 0, 0.8))).toFixed(3) + ")";
        p.piece.style.opacity = mix(0, 1, seg(t, 0, 0.25)).toFixed(3);
        p.fx.forEach(function (el) { blurIn(el, ease(seg(t, 0.12, 0.4)), 60); if (out > 0) blurOut(el, out, 60); });
        if (floor) floor.style.opacity = (seg(t, 0, 0.3) * (1 - out)).toFixed(3);
      },
      row: function (p, t) {
        var split = ease(seg(t, 0.12, 0.5));
        var vw = window.innerWidth;
        p.halves.forEach(function (h, i) {
          var dir = i === 0 ? -1 : 1;
          h.style.transform = "translateX(" + (dir * split * vw * 0.18).toFixed(1) + "px)";
          h.style.opacity = ease(seg(t, 0, 0.2)).toFixed(3);
          h.style.filter = t < 0.2 ? "blur(" + ((1 - seg(t, 0, 0.2)) * 12).toFixed(1) + "px)" : "";
        });
        p.fx.forEach(function (el) { el.style.opacity = ease(seg(t, 0.3, 0.5)).toFixed(3); el.style.transform = "translateX(-50%)"; });
        p.cards.forEach(function (c, i) {
          var d = ease(seg(t, 0.25 + i * 0.07, 0.55 + i * 0.07));
          c.style.opacity = d.toFixed(3);
          c.style.transform = "translate(" + ((1 - d) * 40).toFixed(1) + "vw," + ((1 - d) * 6).toFixed(1) + "vh)";
          c.style.filter = d < 0.999 ? "blur(" + ((1 - d) * 8).toFixed(1) + "px)" : "";
        });
        if (p.cta) { var c = ease(seg(t, 0.55, 0.8)); p.cta.style.opacity = c.toFixed(3); p.cta.style.transform = "translate(-50%," + ((1 - c) * 40).toFixed(1) + "px)"; }
      }
    };

    var WEIGHTS = [1, 1.4, 1.8, 1, 1];   // float, journey, grid, spot, row
    var WSUM = WEIGHTS.reduce(function (a, b) { return a + b; }, 0);
    reel.style.setProperty("--scenes", WSUM);
    var reelTick = false;
    var reelUpdate = function () {
      reelTick = false;
      var rect = reel.getBoundingClientRect();
      var total = reel.offsetHeight - window.innerHeight;
      // độ dài mỗi cảnh (cảnh lưới dài hơn vì có 2 giai đoạn) → quy về g: 0 → 4, mỗi cảnh 1 đơn vị
      var raw = clamp(-rect.top / total, 0, 1) * WSUM, acc = 0, g = 0;
      for (var k = 0; k < WEIGHTS.length; k++) {
        if (raw <= acc + WEIGHTS[k] || k === WEIGHTS.length - 1) { g = k + clamp((raw - acc) / WEIGHTS[k], 0, 1); break; }
        acc += WEIGHTS[k];
      }
      parts.forEach(function (p, i) {
        var t = clamp(g - i, 0, 1);
        // cảnh hiện khi g trong (i - 0.12, i + 1); cảnh đầu hiện sẵn, cảnh cuối giữ lại
        var fadeIn = i === 0 ? 1 : seg(g, i - 0.06, i + 0.08);
        var fadeOut = i === parts.length - 1 ? 0 : seg(g, i + 0.9, i + 1.02);
        var vis = fadeIn * (1 - fadeOut);
        p.el.style.opacity = vis.toFixed(3);
        p.el.classList.toggle("is-on", vis > 0.001);
        if (vis > 0.001) render[p.kind](p, t);
      });
    };
    var onReel = function () {
      if (!reelTick) { reelTick = true; window.requestAnimationFrame(reelUpdate); }
    };

    if (reduceMotion.matches) {
      reel.classList.add("reel--static");
    } else {
      window.addEventListener("scroll", onReel, { passive: true });
      window.addEventListener("resize", function () { measureGrid(); onReel(); });
      measureGrid();
      reelUpdate();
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
