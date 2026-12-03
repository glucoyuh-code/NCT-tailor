/*
  Thử đồ ảo bằng AI — popup trên trang chi tiết suit (templates/partials/tryon_modal.html).
  Trình duyệt chỉ gửi ảnh của khách + màu đang chọn tới máy chủ NCT Tailor;
  máy chủ mới là nơi gọi Wearo (API key không bao giờ có ở đây).
*/
(function () {
  "use strict";

  var dialog = document.querySelector("[data-tryon]");
  var openBtn = document.querySelector("[data-tryon-open]");
  if (!dialog || !openBtn) return;

  var pdp = document.querySelector("[data-pdp]");
  var form = dialog.querySelector('[data-step="upload"]');
  var fileInput = dialog.querySelector("[data-file]");
  var consent = dialog.querySelector("[data-consent]");
  var submitBtn = dialog.querySelector("[data-submit]");
  var drop = dialog.querySelector("[data-drop]");
  var preview = dialog.querySelector("[data-preview]");
  var previewImg = dialog.querySelector("[data-preview-img]");
  var errorBox = dialog.querySelector("[data-error]");
  var resultError = dialog.querySelector("[data-result-error]");
  var loadingSub = dialog.querySelector("[data-loading-sub]");
  var beforeImg = dialog.querySelector("[data-before]");
  var afterImg = dialog.querySelector("[data-after]");
  var downloadLink = dialog.querySelector("[data-download]");
  var maxBytes = parseInt(dialog.getAttribute("data-max-mb"), 10) * 1024 * 1024;
  var ALLOWED = ["image/jpeg", "image/png"];

  var file = null;
  var previewUrl = null;
  var deleteUrl = null;
  var busy = false;
  var slowTimer = null;

  function show(step) {
    dialog.querySelectorAll("[data-step]").forEach(function (el) {
      el.hidden = el.getAttribute("data-step") !== step;
    });
  }

  function setError(box, msg) {
    box.textContent = msg || "";
    box.hidden = !msg;
  }

  function currentColor() {
    return (pdp && pdp.getAttribute("data-current-color")) || "";
  }

  function syncGarment() {
    var color = currentColor();
    var imgs = dialog.querySelectorAll("[data-garment]");
    var match = false;
    imgs.forEach(function (img) { if (img.getAttribute("data-garment") === color) match = true; });
    imgs.forEach(function (img, i) {
      img.hidden = match ? img.getAttribute("data-garment") !== color : i !== 0;
    });
    var shown = dialog.querySelector("[data-garment]:not([hidden])");
    if (shown) dialog.querySelector("[data-garment-name]").textContent = shown.getAttribute("data-garment-label");
  }

  function updateSubmit() {
    submitBtn.disabled = !(file && consent.checked) || busy;
  }

  function clearFile() {
    file = null;
    fileInput.value = "";
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = null;
    previewImg.removeAttribute("src");
    preview.hidden = true;
    drop.hidden = false;
    updateSubmit();
  }

  function pickFile(f) {
    setError(errorBox, "");
    if (!f) return;
    if (ALLOWED.indexOf(f.type) === -1) {
      setError(errorBox, "Chỉ nhận ảnh JPG, JPEG hoặc PNG.");
      return;
    }
    if (f.size > maxBytes) {
      setError(errorBox, "Ảnh quá lớn. Vui lòng chọn ảnh dưới " + (maxBytes / 1048576) + "MB.");
      return;
    }
    clearFile();
    file = f;
    previewUrl = URL.createObjectURL(f);
    previewImg.src = previewUrl;
    preview.hidden = false;
    drop.hidden = true;
    updateSubmit();
  }

  function resetAll() {
    clearFile();
    consent.checked = false;
    deleteUrl = null;
    afterImg.removeAttribute("src");
    downloadLink.removeAttribute("href");
    setError(errorBox, "");
    setError(resultError, "");
    show("upload");
    updateSubmit();
  }

  function csrfToken() {
    var input = form.querySelector('input[name="csrfmiddlewaretoken"]');
    return input ? input.value : "";
  }

  // --- Mở / đóng popup
  openBtn.addEventListener("click", function () {
    syncGarment();
    if (typeof dialog.showModal === "function") dialog.showModal();
    else dialog.setAttribute("open", "");
  });
  dialog.addEventListener("cancel", function (e) { if (busy) e.preventDefault(); });
  dialog.addEventListener("close", function () {
    if (window.location.hash === "#thu-do-ao") history.replaceState(null, "", window.location.pathname);
  });
  dialog.addEventListener("click", function (e) {
    if (e.target === dialog && !busy) dialog.close();  // bấm ra ngoài khung
  });

  // --- Chọn ảnh
  fileInput.addEventListener("change", function () { pickFile(fileInput.files[0]); });
  ["dragenter", "dragover"].forEach(function (ev) {
    drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.add("is-over"); });
  });
  ["dragleave", "drop"].forEach(function (ev) {
    drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.remove("is-over"); });
  });
  drop.addEventListener("drop", function (e) {
    if (e.dataTransfer && e.dataTransfer.files[0]) pickFile(e.dataTransfer.files[0]);
  });
  dialog.querySelector("[data-clear]").addEventListener("click", clearFile);
  consent.addEventListener("change", updateSubmit);

  // --- Gửi ảnh
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (busy) return;
    if (!file) { setError(errorBox, "Vui lòng chọn một ảnh toàn thân."); return; }
    if (!consent.checked) { setError(errorBox, "Vui lòng đánh dấu đồng ý trước khi gửi ảnh."); return; }

    var data = new FormData();
    data.append("photo", file, file.name);
    data.append("consent", "yes");
    data.append("color", currentColor());

    busy = true;
    updateSubmit();
    setError(errorBox, "");
    loadingSub.textContent = "Có thể mất hơn một phút. Vui lòng không đóng cửa sổ.";
    show("loading");
    slowTimer = setTimeout(function () {
      loadingSub.textContent = "Vẫn đang xử lý. Vui lòng đợi thêm…";
    }, 45000);

    fetch(dialog.getAttribute("data-endpoint"), {
      method: "POST",
      body: data,
      headers: { "X-CSRFToken": csrfToken() },
      credentials: "same-origin",
    })
      .then(function (res) {
        return res.json().catch(function () {
          return { ok: false, error: "Máy chủ phản hồi không hợp lệ (mã " + res.status + "). Vui lòng thử lại." };
        });
      })
      .then(function (json) {
        if (!json.ok) throw new Error(json.error || "Không tạo được ảnh. Vui lòng thử lại.");
        deleteUrl = json.delete_url;
        beforeImg.src = previewUrl;
        afterImg.src = json.result_url;
        downloadLink.href = json.download_url;
        dialog.querySelector("[data-expires]").textContent = json.expires_minutes;
        show("result");
      })
      .catch(function (err) {
        var msg = err && err.message;
        if (!msg || err.name === "TypeError") msg = "Không kết nối được máy chủ. Kiểm tra mạng và thử lại.";
        show("upload");
        setError(errorBox, msg);
      })
      .finally(function () {
        busy = false;
        clearTimeout(slowTimer);
        updateSubmit();
      });
  });

  // --- Kết quả: thử lại / xóa
  dialog.querySelectorAll("[data-restart]").forEach(function (btn) {
    btn.addEventListener("click", resetAll);
  });
  dialog.querySelector("[data-delete]").addEventListener("click", function () {
    if (!deleteUrl) { resetAll(); return; }
    fetch(deleteUrl, {
      method: "POST",
      headers: { "X-CSRFToken": csrfToken() },
      credentials: "same-origin",
    })
      .then(function (res) {
        if (!res.ok) throw new Error();
        clearFile();
        afterImg.removeAttribute("src");
        beforeImg.removeAttribute("src");
        downloadLink.removeAttribute("href");
        deleteUrl = null;
        show("deleted");
      })
      .catch(function () {
        setError(resultError, "Chưa xóa được ảnh. Vui lòng thử lại.");
      });
  });

  // Địa chỉ cũ /thu-do-ao/ chuyển về đây kèm #thu-do-ao → tự mở popup.
  if (window.location.hash === "#thu-do-ao") openBtn.click();
})();
