/*
  NCT Tailor — Thử đồ ảo (DEMO), JavaScript thuần.

  Nguồn: chuyển thể từ SamurAIGPT/ai-tryon (MIT, xem THIRD_PARTY_NOTICES.md):
    - src/app/page.js
        · state + setState      ← các useState (personImage, resultImage, generatingStatus, generatingError)
        · handleUpload           ← handleUpload(e, type): đọc file, cập nhật ảnh, xóa kết quả cũ
        · nút xóa ảnh            ← nút "Clear photo" (setPersonImage(""); setResultImage(""))
        · khung "Ảnh đầu vào"    ← khối "Input Photos" nổi trên ảnh kết quả
        · handleDownload         ← handleDownload(): blob → <a download>
    - src/app/api/upload/route.js
        · ảnh thành data URL     ← nhánh dự phòng base64 (ở đây làm ngay trên trình duyệt,
                                    không gửi ảnh lên máy chủ)
  Bỏ đi: MuAPI, đăng nhập NextAuth, credits/Stripe, Prisma, polling /api/tryons, đồng hồ đếm giây.
  Viết mới: bước cắt ảnh (canvas, kéo + phóng to), kéo-thả file, kiểm tra kích thước/định dạng.

  Kết quả là cặp ảnh minh họa chuẩn bị sẵn (data-before / data-after), KHÔNG phải AI xử lý ảnh khách.
*/
(function () {
  "use strict";

  var root = document.querySelector("[data-tryon]");
  if (!root) return;

  var MAX_BYTES = 10 * 1024 * 1024; // "PNG, JPG up to 10MB" như bản gốc
  var TYPES = ["image/png", "image/jpeg", "image/webp"];
  var OUT_W = 800;
  var OUT_H = 1000; // khung 4:5 giống ô kết quả aspect-[4/5] của bản gốc

  /* ---------------------------------------------------------------- trạng thái
     Bản gốc dùng nhiều useState; ở đây gom vào một object + render(). */
  var state = {
    step: "upload",        // "upload" | "crop" | "result"
    status: "",            // "" | "loading" | "error"  (generatingStatus trong bản gốc)
    error: "",             // generatingError
    personImage: "",       // data URL ảnh khách đã chọn
    croppedImage: "",      // data URL sau khi cắt
    fileName: ""
  };

  var $ = function (sel) { return root.querySelector(sel); };
  var panels = {
    upload: $('[data-panel="upload"]'),
    crop: $('[data-panel="crop"]'),
    result: $('[data-panel="result"]')
  };
  var fileInput = $("[data-file]");
  var drop = $("[data-drop]");
  var preview = $("[data-preview]");
  var previewImg = $("[data-preview-img]");
  var errorEl = $("[data-error]");
  var toCrop = $("[data-to-crop]");
  var canvas = $("[data-crop-canvas]");
  var ctx = canvas.getContext("2d");
  var cropper = $("[data-cropper]");
  var zoomInput = $("[data-zoom]");
  var resultPerson = $("[data-result-person]");

  function setState(patch) {
    Object.keys(patch).forEach(function (k) { state[k] = patch[k]; });
    render();
  }

  function render() {
    Object.keys(panels).forEach(function (k) { panels[k].hidden = state.step !== k; });
    root.querySelectorAll("[data-step-dot]").forEach(function (dot) {
      var order = ["upload", "crop", "result"];
      var i = order.indexOf(dot.getAttribute("data-step-dot"));
      var cur = order.indexOf(state.step);
      dot.classList.toggle("is-current", i === cur);
      dot.classList.toggle("is-done", i < cur);
    });

    // bước 1: ô chọn ảnh hoặc ảnh xem trước
    var hasPhoto = !!state.personImage;
    drop.hidden = hasPhoto;
    preview.hidden = !hasPhoto;
    if (hasPhoto) previewImg.src = state.personImage;
    toCrop.disabled = !hasPhoto || state.status === "loading";
    drop.classList.toggle("is-loading", state.status === "loading");

    errorEl.hidden = state.status !== "error";
    errorEl.textContent = state.error;

    if (state.step === "result" && state.croppedImage) resultPerson.src = state.croppedImage;
  }

  /* ---------------------------------------------------------------- bước 1: tải ảnh
     Chuyển từ handleUpload(e, type) trong page.js. Thay fetch("/api/upload") bằng
     FileReader → data URL (giống nhánh dự phòng base64 của upload/route.js). */
  function handleUpload(file) {
    if (!file) return;
    if (TYPES.indexOf(file.type) === -1) {
      setState({ status: "error", error: "Định dạng chưa hỗ trợ. Chọn ảnh PNG, JPG hoặc WEBP." });
      return;
    }
    if (file.size > MAX_BYTES) {
      setState({ status: "error", error: "Ảnh lớn hơn 10MB. Chọn ảnh nhỏ hơn hoặc giảm kích thước ảnh." });
      return;
    }
    setState({ status: "loading", error: "" });
    var reader = new FileReader();
    reader.onload = function () {
      // giống bản gốc: có ảnh mới thì xóa kết quả cũ
      setState({ status: "", personImage: reader.result, croppedImage: "", fileName: file.name });
    };
    reader.onerror = function () {
      setState({ status: "error", error: "Không đọc được ảnh này. Thử một ảnh khác." });
    };
    reader.readAsDataURL(file);
  }

  fileInput.addEventListener("change", function (e) {
    handleUpload(e.target.files && e.target.files[0]);
    fileInput.value = "";
  });

  ["dragenter", "dragover"].forEach(function (t) {
    drop.addEventListener(t, function (e) { e.preventDefault(); drop.classList.add("is-over"); });
  });
  ["dragleave", "drop"].forEach(function (t) {
    drop.addEventListener(t, function (e) { e.preventDefault(); drop.classList.remove("is-over"); });
  });
  drop.addEventListener("drop", function (e) {
    handleUpload(e.dataTransfer.files && e.dataTransfer.files[0]);
  });

  // nút xóa ảnh — từ nút "Clear photo" của bản gốc
  $("[data-clear]").addEventListener("click", function () {
    setState({ personImage: "", croppedImage: "", status: "", error: "" });
    fileInput.focus();
  });

  /* ---------------------------------------------------------------- bước 2: cắt ảnh (mới) */
  var img = new Image();
  var view = { scale: 1, minScale: 1, x: 0, y: 0 }; // x, y: vị trí góc trái-trên của ảnh trên canvas

  function fitImage() {
    var cw = canvas.width, ch = canvas.height;
    view.minScale = Math.max(cw / img.naturalWidth, ch / img.naturalHeight); // phủ kín khung
    view.scale = view.minScale;
    zoomInput.value = 1;
    view.x = (cw - img.naturalWidth * view.scale) / 2;
    view.y = (ch - img.naturalHeight * view.scale) / 2;
    clampView();
    draw();
  }

  function clampView() {
    var w = img.naturalWidth * view.scale, h = img.naturalHeight * view.scale;
    view.x = Math.min(0, Math.max(canvas.width - w, view.x));
    view.y = Math.min(0, Math.max(canvas.height - h, view.y));
  }

  function draw() {
    ctx.fillStyle = "#e6e7ec";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    if (!img.naturalWidth) return;
    ctx.drawImage(img, view.x, view.y, img.naturalWidth * view.scale, img.naturalHeight * view.scale);
  }

  function setZoom(z) {
    var cx = canvas.width / 2, cy = canvas.height / 2;
    var ix = (cx - view.x) / view.scale, iy = (cy - view.y) / view.scale; // điểm ảnh ở giữa khung
    view.scale = view.minScale * z;
    view.x = cx - ix * view.scale;
    view.y = cy - iy * view.scale;
    clampView();
    draw();
  }

  zoomInput.addEventListener("input", function () { setZoom(+zoomInput.value); });

  var drag = null;
  cropper.addEventListener("pointerdown", function (e) {
    var r = canvas.getBoundingClientRect();
    drag = { x: e.clientX, y: e.clientY, ratio: canvas.width / r.width };
    cropper.setPointerCapture(e.pointerId);
    cropper.classList.add("is-dragging");
  });
  cropper.addEventListener("pointermove", function (e) {
    if (!drag) return;
    view.x += (e.clientX - drag.x) * drag.ratio;
    view.y += (e.clientY - drag.y) * drag.ratio;
    drag.x = e.clientX;
    drag.y = e.clientY;
    clampView();
    draw();
  });
  function endDrag() { drag = null; cropper.classList.remove("is-dragging"); }
  cropper.addEventListener("pointerup", endDrag);
  cropper.addEventListener("pointercancel", endDrag);

  cropper.addEventListener("wheel", function (e) {
    e.preventDefault();
    var z = Math.min(3, Math.max(1, +zoomInput.value - e.deltaY * 0.0015));
    zoomInput.value = z;
    setZoom(z);
  }, { passive: false });

  cropper.addEventListener("keydown", function (e) {
    var step = 24;
    var moves = { ArrowLeft: [step, 0], ArrowRight: [-step, 0], ArrowUp: [0, step], ArrowDown: [0, -step] };
    if (moves[e.key]) {
      e.preventDefault();
      view.x += moves[e.key][0];
      view.y += moves[e.key][1];
      clampView();
      draw();
    } else if (e.key === "+" || e.key === "=" || e.key === "-") {
      e.preventDefault();
      var z = Math.min(3, Math.max(1, +zoomInput.value + (e.key === "-" ? -0.1 : 0.1)));
      zoomInput.value = z;
      setZoom(z);
    }
  });

  toCrop.addEventListener("click", function () {
    img.onload = function () {
      setState({ step: "crop" });
      fitImage();
      cropper.focus();
    };
    img.src = state.personImage;
  });

  $("[data-back-upload]").addEventListener("click", function () {
    setState({ step: "upload" });
  });

  $("[data-confirm-crop]").addEventListener("click", function () {
    var out = document.createElement("canvas");
    out.width = OUT_W;
    out.height = OUT_H;
    var k = OUT_W / canvas.width;
    var octx = out.getContext("2d");
    octx.drawImage(img, view.x * k, view.y * k, img.naturalWidth * view.scale * k, img.naturalHeight * view.scale * k);
    // Chuyển sang bước kết quả: hiển thị ngay cặp ảnh chuẩn bị sẵn, không giả lập "đang xử lý AI".
    setState({ step: "result", croppedImage: out.toDataURL("image/jpeg", 0.9) });
    panels.result.scrollIntoView({ block: "start", behavior: "smooth" });
  });

  /* ---------------------------------------------------------------- bước 3: kết quả */
  // Chuyển từ handleDownload(): dữ liệu → blob → thẻ <a download>, rồi dọn URL.
  $("[data-download]").addEventListener("click", function () {
    if (!state.croppedImage) return;
    fetch(state.croppedImage)
      .then(function (r) { return r.blob(); })
      .then(function (blob) {
        var url = URL.createObjectURL(blob);
        var a = document.createElement("a");
        a.href = url;
        a.download = "nct-tailor-anh-da-cat.jpg";
        document.body.appendChild(a);
        a.click();
        URL.revokeObjectURL(url);
        document.body.removeChild(a);
      })
      .catch(function () { window.open(state.croppedImage, "_blank"); });
  });

  $("[data-restart]").addEventListener("click", function () {
    setState({ step: "upload", personImage: "", croppedImage: "", status: "", error: "" });
    fileInput.focus();
  });

  render();
})();
