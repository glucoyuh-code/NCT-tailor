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

  /* ---------------------------------------------------------- 3. story (theo video mẫu) */
  // Một dòng thời gian T (đơn vị tùy ý) ánh xạ từ vị trí cuộn trong khối ghim. Mọi chuyển động
  // tính lại từ T mỗi khung hình → cuộn ngược tua lùi chính xác.
  var tale = document.querySelector("[data-tale]");
  if (tale) {
    var clamp = function (v, a, b) { return Math.min(b, Math.max(a, v)); };
    var seg = function (t, a, b) { return clamp((t - a) / (b - a), 0, 1); };
    var ease = function (x) { return 1 - Math.pow(1 - x, 3); };
    var easeIO = function (x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
    var mix = function (a, b, x) { return a + (b - a) * x; };

    var $ = function (sel) { return tale.querySelector(sel); };
    var bg = { intro: $('[data-bg="intro"]'), paper: $('[data-bg="paper"]'), end: $('[data-bg="end"]') };
    var type = $("[data-type]"), top = $("[data-top]"), word = $("[data-word]"), bottom = $("[data-bottom]");
    var tagline = $("[data-tagline]"), chapterEl = $("[data-chapter]");
    var flash = $("[data-flash]"), flashImgs = Array.prototype.slice.call(flash.querySelectorAll("img"));
    var rounds = Array.prototype.slice.call(tale.querySelectorAll("[data-round]")).map(function (r) {
      return { el: r, pics: Array.prototype.slice.call(r.querySelectorAll("[data-pic]")) };
    });
    var titles = Array.prototype.slice.call(tale.querySelectorAll("[data-chapters] li")).map(function (li, i) {
      return "0" + (i + 1) + " · " + li.getAttribute("data-title");
    });

    // 5 ảnh đặt trên một quỹ đạo elip quanh tâm (giữa 2 dòng chữ, không đè chữ).
    // Mỗi vòng: 5 ảnh XOAY theo quỹ đạo vào chỗ (−72° → 0°), dừng, rồi xoay tiếp ra (0° → +72°) nhường vòng sau.
    // 4 ảnh ở 4 góc quỹ đạo ngoài (hai bên chữ) + 1 ảnh lớn ở giữa (quỹ đạo nhỏ, nằm gọn giữa 2 dòng chữ)
    var BASE_ANG = [-148, -32, 0, 32, 148];                  // độ; 0° = bên phải, 90° = dưới
    var RATIO = [3 / 4, 1, 4 / 3, 4 / 3, 3 / 4];            // tỉ lệ khung theo ảnh
    var SIZES = [[1, 1, 1, 1, 1], [0.8, 1.15, 1.2, 0.85, 1.1], [1.15, 0.85, 0.9, 1.2, 0.9], [0.9, 1.1, 1.05, 0.9, 1.2]];

    // mốc thời gian
    var M = { reveal: [0.5, 1.3], paper: 3.0, shrink: [3.4, 4.4], split: [4.6, 5.3],
              tagIn: [5.0, 5.5], tagOut: [5.9, 6.2], close: [6.1, 6.5], fOpen: [6.5],
              r0: 7.2, rLen: 1.45, end: [12.9, 13.3], zoom: [13.4, 14.5] };
    var TOTAL = 14.7;
    var NAVY = "#1a1c4e", CREAM = "#f5f2eb";

    var FL_OPEN = 350, FL_RUN = flashImgs.length * 110, FL_CLOSE = 450;
    var flashState = 0, flashStart = 0;   // 0 chưa chạy · 1 đang chạy · 2 đã xong
    var hint = $("[data-hint]");
    // mở đầu tự chạy (không cần cuộn): "NCT TAILOR" nền xanh → giữ 0,8s → nền trắng + "CÂU CHUYỆN" hiện
    var INTRO_HOLD = 800, INTRO_RUN = 1000;
    var introState = 0, introStart = 0;      // 0 chưa · 1 đang chạy · 2 xong
    var tickIntro = function () {
      render();
      if (introState === 1) window.requestAnimationFrame(tickIntro);
    };
    var tickFlash = function () {
      render();
      if (flashState === 1) window.requestAnimationFrame(tickFlash);
    };
    var render = function () {
      var vw = window.innerWidth, vh = window.innerHeight;
      var mobile = vw < 720;
      var rect = tale.getBoundingClientRect();
      var span = tale.offsetHeight - vh;
      var T = clamp(-rect.top / span, 0, 1) * TOTAL;

      // --- nền
      var rectTop = tale.getBoundingClientRect().top;
      if (rectTop > vh * 0.6) introState = 0;                         // rời khỏi phía trên → lần sau chạy lại
      if (introState === 0 && rectTop <= 2) { introState = 1; introStart = performance.now(); window.requestAnimationFrame(tickIntro); }
      var introP = introState === 2 ? 1 : (introState === 1 ? clamp((performance.now() - introStart - INTRO_HOLD) / INTRO_RUN, 0, 1) : 0);
      if (introState === 1 && introP >= 1) introState = 2;
      if (T >= M.shrink[0]) introP = 1;
      var paperOp = T >= M.end[0] ? 1 - seg(T, M.end[0], M.end[1]) : easeIO(introP);
      bg.paper.style.opacity = paperOp.toFixed(3);
      bg.end.style.opacity = seg(T, M.end[0], M.end[1]).toFixed(3);
      var dark = paperOp < 0.5;
      type.style.color = dark ? CREAM : NAVY;

      // --- chữ dòng trên
      // bỏ bước "BIẾT VỀ" / "KHÁM PHÁ": dòng trên luôn là "CÂU CHUYỆN"
      var rv = ease(introP);
      word.style.transform = "translateY(" + ((1 - rv) * 105).toFixed(1) + "%)";
      top.style.opacity = T >= M.end[0] ? (1 - seg(T, M.end[0], M.end[0] + 0.25)).toFixed(3) : (rv > 0 ? 1 : 0);
      // trước khi "BIẾT VỀ" hiện: dòng trên không chiếm chỗ → NCT TAILOR nằm giữa
      var big = mobile ? vw * 0.105 : Math.min(vw * 0.1, vh * 0.17);
      var small = clamp(vw * 0.03, 22, 46);
      var fs = mix(big, small, easeIO(seg(T, M.shrink[0], M.shrink[1])));
      // phóng to cuối cùng
      var z = easeIO(seg(T, M.zoom[0], M.zoom[1]));
      if (z > 0) fs = mix(small, big, z);              // phóng về đúng cỡ "NCT TAILOR" lúc đầu rồi dừng
      type.style.setProperty("--fs", fs.toFixed(2) + "px");
      top.style.marginBottom = (-(1 - rv) * fs).toFixed(1) + "px";

      // --- khoảng tách giữa 2 dòng
      var closeGap = small * 0.25;
      var splitGap = Math.max(small * 2.4, vh * 0.07);
      var flashH = Math.min(vw * 0.42, 620) / 1.5;
      // ảnh dập chạy theo THỜI GIAN, một lượt: mở khung → dập hết ảnh → tự khép, chữ tự thu về.
      // Kích hoạt khi cuộn tới; cuộn ngược lên trên thì đặt lại để xem lại được.
      var inFlashZone = T >= M.fOpen[0] && T < M.r0;
      if (T < M.fOpen[0]) flashState = 0;
      if (T >= M.r0 && flashState !== 2) flashState = 2;
      if (inFlashZone && flashState === 0) { flashState = 1; flashStart = performance.now(); tickFlash(); }
      var ft = flashState === 1 ? performance.now() - flashStart : 0;
      var fo = flashState === 1 ? ease(clamp(ft / FL_OPEN, 0, 1)) : 0;
      var fc = flashState === 1 ? ease(clamp((ft - FL_OPEN - FL_RUN) / FL_CLOSE, 0, 1)) : 0;
      if (flashState === 1 && ft >= FL_OPEN + FL_RUN + FL_CLOSE) flashState = 2;
      var gap = mix(0, splitGap, ease(seg(T, M.split[0], M.split[1])));
      gap = mix(gap, closeGap, ease(seg(T, M.close[0], M.close[1])));
      gap = mix(gap, flashH / 2 + small * 0.9, fo * (1 - fc));
      // trong 4 vòng: "CÂU CHUYỆN" lên sát trên, "NCT TAILOR" xuống sát dưới, chừa giữa cho ảnh
      var rOpen = ease(seg(T, M.r0 - 0.05, M.r0 + 0.35)) * (1 - ease(seg(T, M.end[0] - 0.4, M.end[0])));
      var hdr = document.getElementById("site-header");
      var hdrH = hdr ? hdr.offsetHeight : 72;
      gap = mix(gap, vh / 2 - hdrH - small * 2.4, rOpen);   // chừa header + dấu tiếng Việt
      if (T >= M.end[0]) gap = mix(closeGap, 0, seg(T, M.end[0], M.end[1]));
      type.style.setProperty("--gap", gap.toFixed(1) + "px");
      tagline.style.opacity = (ease(seg(T, M.tagIn[0], M.tagIn[1])) * (1 - seg(T, M.tagOut[0], M.tagOut[1]))).toFixed(3);

      // --- ảnh chớp
      var fOpenAmt = fo * (1 - fc);
      flash.style.clipPath = "inset(" + ((1 - fOpenAmt) * 50).toFixed(2) + "% 0)";
      var fi = Math.min(flashImgs.length - 1, Math.floor(clamp((ft - FL_OPEN) / FL_RUN, 0, 0.9999) * flashImgs.length));
      flashImgs.forEach(function (img, i) { img.classList.toggle("is-on", fOpenAmt > 0.001 && i === fi); });
      // gợi ý cuộn tiếp: hiện sau khi dập xong, tắt khi vòng ảnh bắt đầu
      hint.style.opacity = (flashState === 2 && T < M.r0) ? 1 : 0;

      // --- 4 vòng × 5 ảnh xoay bung ra
      var activeRound = -1;
      rounds.forEach(function (r, ri) {
        var u = (T - (M.r0 + ri * M.rLen)) / M.rLen;
        var on = u > 0 && u < 1;
        r.el.classList.toggle("is-on", on);
        if (!on) return;
        activeRound = ri;
        // vùng trống giữa 2 dòng chữ (đã trừ tên chương dưới dòng trên)
        var hdrH2 = (document.getElementById("site-header") || {}).offsetHeight || 72;
        var gapR = vh / 2 - hdrH2 - small * 2.4;
        var topBound = -gapR + small * 0.8 + 46, botBound = gapR - small * 0.9;
        var cy = (topBound + botBound) / 2, halfH = (botBound - topBound) / 2;
        var rxO = mobile ? vw * 0.3 : Math.min(vw * 0.26, 620);
        var ryO = mobile ? gapR * 0.55 : gapR * 0.95;
        var hOut = mobile ? Math.min(vw * 0.3, vh * 0.2) : Math.min(vh * 0.4, vw * 0.19);
        var hMid = Math.min(halfH * 1.85, mobile ? vw * 0.5 : vh * 0.42);
        var inA = easeIO(seg(u, 0.0, 0.36)), outA = easeIO(seg(u, 0.72, 1));
        var turn = -72 * (1 - inA) + 72 * outA;            // xoay theo quỹ đạo
        r.pics.forEach(function (img, i) {
          var mid = i === 2;
          var ang = (BASE_ANG[i] + turn) * Math.PI / 180;
          var depth = Math.sin(ang);                        // dưới = gần (to, nổi), trên = xa
          var h = (mid ? hMid : hOut) * SIZES[ri % SIZES.length][i] * (0.88 + 0.12 * depth);
          var w = h * RATIO[i];
          img.style.width = w.toFixed(1) + "px";
          img.style.height = h.toFixed(1) + "px";
          img.style.zIndex = String(mid ? 25 : Math.round(10 + depth * 10));
          var x = mid ? (rxO * 0.12) * Math.cos(ang) - rxO * 0.12 : rxO * Math.cos(ang);
          var y = mid ? cy + 14 * Math.sin(ang) : ryO * Math.sin(ang);
          img.style.opacity = (Math.min(1, inA * 1.8) * (1 - Math.min(1, outA * 1.8))).toFixed(3);
          img.style.transform = "translate(-50%,-50%) translate3d(" + x.toFixed(1) + "px," + y.toFixed(1) + "px,0)";
        });
      });
      chapterEl.textContent = activeRound >= 0 ? (titles[activeRound] || "") : "";
      chapterEl.style.opacity = activeRound >= 0 ? rOpen.toFixed(3) : 0;
      chapterEl.style.transform = "translate(-50%, calc(-50% - " + (gap - small * 1.9).toFixed(1) + "px))";
    };

    var taleTick = false;
    var onTale = function () { if (!taleTick) { taleTick = true; window.requestAnimationFrame(function () { taleTick = false; render(); }); } };
    if (reduceMotion.matches) {
      tale.classList.add("tale--static");
    } else {
      window.addEventListener("scroll", onTale, { passive: true });
      window.addEventListener("resize", onTale);
      render();
      initTaleSteps();
    }

    // ----- Đi từng bước: trong khối này, mỗi lần cuộn (mạnh hay nhẹ) chỉ sang ĐÚNG một mục kế tiếp.
    // Các điểm dừng (theo T). Ở điểm ảnh dập: chờ ảnh dập xong mới cho đi tiếp.
    function initTaleSteps() {
      var STOPS = [0, 4.45, 5.6, 6.62];       // 0: mở đầu tự chạy
      for (var r = 0; r < rounds.length; r++) STOPS.push(M.r0 + r * M.rLen + M.rLen * 0.58);
      STOPS.push(M.end[1] + 0.05, M.zoom[1] + 0.15);
      var busy = false, cooldownUntil = 0;

      var tTop = function () { return tale.getBoundingClientRect().top + window.scrollY; };
      var spanPx = function () { return tale.offsetHeight - window.innerHeight; };
      var yOf = function (T) { return tTop() + spanPx() * T / TOTAL; };
      var curT = function () { return clamp(-tale.getBoundingClientRect().top / spanPx(), 0, 1) * TOTAL; };
      // đang ở trong khối ghim (kể cả vừa chạm mép trên)
      var engaged = function () {
        var top = tale.getBoundingClientRect().top;
        return top <= 2 && top >= -spanPx() - 2;
      };

      var tween = function (toY, done) {
        var fromY = window.scrollY, dist = toY - fromY, dur = Math.min(1100, 600 + Math.abs(dist) * 0.25), t0 = performance.now();
        busy = true;
        var step = function (now) {
          var k = clamp((now - t0) / dur, 0, 1);
          window.scrollTo({ top: fromY + dist * easeIO(k), behavior: "instant" });
          if (k < 1) window.requestAnimationFrame(step);
          else { busy = false; cooldownUntil = performance.now() + 250; if (done) done(); }
        };
        window.requestAnimationFrame(step);
      };

      // trả về true nếu đã xử lý (chặn cuộn gốc)
      var go = function (dir) {
        var T = curT();
        if (busy || performance.now() < cooldownUntil) return true;
        if (flashState === 1) return true;      // đang dập ảnh: đợi
        if (introState === 1 && dir > 0) return true;   // mở đầu đang tự chạy: đợi
        var i;
        if (dir > 0) {
          for (i = 0; i < STOPS.length; i++) if (STOPS[i] > T + 0.02) break;
          if (i >= STOPS.length) return false;  // đã tới điểm cuối → cuộn tiếp ra khỏi khối
        } else {
          for (i = STOPS.length - 1; i >= 0; i--) if (STOPS[i] < T - 0.02) break;
          if (i < 0) return false;              // ở điểm đầu → cuộn lên khỏi khối
        }
        tween(yOf(STOPS[i]));
        return true;
      };

      // vào khối từ phía trên khi cuộn xuống: bắt về điểm dừng đầu
      var entering = function (dir) {
        var top = tale.getBoundingClientRect().top;
        return dir > 0 && top > 2 && top < window.innerHeight * 0.35;
      };
      var handle = function (dir, e) {
        if (entering(dir)) { e.preventDefault(); if (!busy) tween(yOf(0)); return; }
        if (!engaged()) return;
        if (go(dir)) e.preventDefault();
      };

      window.addEventListener("wheel", function (e) {
        if (Math.abs(e.deltaY) < 2) return;
        handle(e.deltaY > 0 ? 1 : -1, e);
      }, { passive: false });

      var touchY = null, touchHandled = false;
      window.addEventListener("touchstart", function (e) { touchY = e.touches[0].clientY; touchHandled = false; }, { passive: true });
      window.addEventListener("touchmove", function (e) {
        if (touchY === null) return;
        var dy = touchY - e.touches[0].clientY;
        var dir = dy > 0 ? 1 : -1;
        if (!engaged() && !entering(dir)) return;
        if (touchHandled) { e.preventDefault(); return; }
        if (Math.abs(dy) > 24) { touchHandled = true; handle(dir, e); }
        else if (engaged()) e.preventDefault();
      }, { passive: false });
      window.addEventListener("touchend", function () { touchY = null; }, { passive: true });

      // nút "Bỏ qua": cuộn thẳng tới phần sau của trang
      var skip = tale.querySelector("[data-skip]");
      if (skip) skip.addEventListener("click", function () {
        flashState = 2;
        tween(tale.getBoundingClientRect().top + window.scrollY + tale.offsetHeight + 1);
      });

      window.addEventListener("keydown", function (e) {
        var k = e.key;
        var dir = (k === "ArrowDown" || k === "PageDown" || (k === " " && !e.shiftKey)) ? 1 :
                  (k === "ArrowUp" || k === "PageUp" || (k === " " && e.shiftKey)) ? -1 : 0;
        if (!dir || /input|textarea|select/i.test((e.target && e.target.tagName) || "")) return;
        handle(dir, e);
      });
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
